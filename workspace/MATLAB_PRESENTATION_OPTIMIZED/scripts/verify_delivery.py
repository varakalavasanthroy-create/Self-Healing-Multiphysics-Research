"""Verify the editable Office deck, source claims, and both render formats."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import re
import sys
import unicodedata

from lxml import etree
import pymupdf as fitz
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

from assemble_office_deck import NS, tag
from prepare_evidence import OLD, OUT, WORK, TITLES, load_json, sha, table

STEM='MATLAB_Self_Healing_15_Stage_Optimized'
QA=OUT/'quality_checks'
RENDER=OUT/'rendered_slides'


def ink_text(text):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',text)).casefold()


def contact_sheet(pictures,target,columns=3,cell=(640,381)):
    width,height=cell
    rows=(len(pictures)+columns-1)//columns
    canvas=Image.new('RGB',(width*columns,height*rows),'#eeeeee')
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('times.ttf',16)
    for i,(image,label) in enumerate(pictures):
        x,y=(i%columns)*width,(i//columns)*height
        image=image.copy()
        image.thumbnail((width-14,height-26),Image.Resampling.LANCZOS)
        canvas.paste(image,(x+(width-image.width)//2,y+6))
        draw.text((x+11,y+height-23),label,fill='black',font=font)
    canvas.save(target)


def verify_scientific_values():
    # Reuse the original source-level checks without building or touching the original deck.
    sys.path.insert(0,str(OLD/'scripts'))
    from verify_deck import check_claims
    check_claims()


def main():
    verify_scientific_values()
    manifest=load_json(OUT/'Figure_Source_Manifest.json')
    mapping=table(OUT/'Equation_Figure_Mapping_Optimized.csv')
    assert len(mapping)==len(manifest['stages'])==15
    assert len(manifest['original_equation_object_review'])==56
    assert [row['title'] for row in mapping]==list(TITLES)
    report=load_json(OLD/'quality_checks/presentation_qc.json')
    for key,old_key in (('original_deck','PPTX_sha256'),('original_pdf','PDF_sha256')):
        pin=manifest[key]
        assert sha(WORK/pin['path'])==pin['sha256']==report[old_key],f'Original file changed: {pin["path"]}'
    for stage in manifest['stages']:
        display=stage['display']
        if display.get('path'):
            assert sha(OUT/display['path'])==display['sha256']
            if display.get('vector_source'):
                assert sha(OUT/display['vector_source'])==display['vector_sha256']
                assert stage['originals']
        for o in stage['originals']:
            assert sha(OUT/o['preserved_original'])==o['workspace_original']['sha256']
        for ref in display.get('numerical_sources',[])+stage['prior_numerical_sources']:
            assert sha(WORK/ref['path'])==ref['sha256']
    pptx=OUT/(STEM+'.pptx')
    pdf=OUT/(STEM+'.pdf')
    final_tiles=[]; pdf_tiles=[]; stats=[]
    equations=load_json(QA/'equations.json')
    expected=Counter(x['slide'] for x in equations.values())
    qa_pdf=QA/'pdf_render'
    qa_pdf.mkdir(exist_ok=True)
    check_words={
        1:['MATLAB-based analysis','and optimization'],
        2:['18 software phases','92 required software checks passed','Simulink comparison was not executed'],
        3:['64 simulated centres','400 µm cube'],
        4:['40.28','17.76','20.14','2.38'],
        5:['0.4213','201.4','11.84'],
        9:['100,000','40.2036','0.06205'],
        10:['0.862','0.597','0.04443','0.03307'],
        11:['27 candidates','six nondominated'],
        12:['240 exact synthetic failures','119.996','4.0123'],
        14:['1.41607','1.29594','2.21358'],
        15:['16.8009','5.5829','0.8818272','5.96','Four archived benchmarks passed'],
    }
    pdf_fonts=set()
    with ZipFile(pptx) as archive, fitz.open(pdf) as doc:
        assert archive.testzip() is None
        assert len([n for n in archive.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)])==len(doc)==15
        assert not any('notesSlide' in n or 'notesMaster' in n for n in archive.namelist())
        media_hashes={hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist() if n.startswith('ppt/media/')}
        for i,page in enumerate(doc,1):
            slide=etree.fromstring(archive.read(f'ppt/slides/slide{i}.xml'))
            assert not slide.xpath('./p:timing|./p:transition',namespaces=NS)
            assert slide.xpath('./p:cSld/p:bg/p:bgPr/a:solidFill/a:srgbClr/@val',namespaces=NS)==['FFFFFF']
            assert len(slide.xpath('.//p:sp/p:nvSpPr/p:nvPr/p:ph[@type="title" or @type="ctrTitle"]',
                                   namespaces=NS))==1
            assert set(slide.xpath('.//a:srgbClr/@val',namespaces=NS))<={
                '000000','FFFFFF','D8D8D8','555555','8A8A8A','A0A0A0'}
            for latin in slide.xpath('.//a:rPr/a:latin|.//a:defRPr/a:latin',namespaces=NS):
                is_math=any(node.tag==tag('m:oMath') for node in latin.iterancestors())
                assert latin.get('typeface')==('Cambria Math' if is_math else 'Times New Roman'),(i,latin.attrib)
            assert len(slide.xpath('.//a14:m',namespaces=NS))==expected[i]
            if i in (5,9,14):
                assert slide.xpath('.//m:rad',namespaces=NS)
            if i==13:
                assert len(slide.xpath('.//m:acc',namespaces=NS))>=2
            if i==4:
                assert slide.xpath('.//a:tbl',namespaces=NS)
            display=manifest['stages'][i-1]['display']
            if display.get('path'):
                assert display['sha256'] in media_hashes
                assert slide.xpath('./p:cSld/p:spTree/p:pic',namespaces=NS)
            else:
                assert i in (2,4,12)
            slide_text=' '.join(slide.xpath('.//a:t/text()',namespaces=NS))
            pdf_text=page.get_text()
            assert 'MATLAB Engineering Report' in slide_text and 'MATLAB Engineering Report' in pdf_text
            assert ink_text(TITLES[i-1]) in ink_text(pdf_text)
            for word in check_words.get(i,[]):
                assert ink_text(word) in ink_text(slide_text), (i,word)
            assert tuple(page.rect)==(0,0,960,540)
            fonts={font[3] for font in doc.get_page_fonts(i-1)}
            assert all('TimesNewRoman' in f or 'CambriaMath' in f for f in fonts),(i,fonts)
            pdf_fonts|=fonts
            native=Image.open(RENDER/f'slide-{i:02d}.png').convert('RGB')
            assert native.size==(1920,1080)
            raw=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
            pdf_render=Image.frombytes('RGB',(raw.width,raw.height),raw.samples)
            pdf_render.save(qa_pdf/f'pdf-{i:02d}.png')
            diff=ImageChops.difference(native.filter(ImageFilter.GaussianBlur(2)),
                                       pdf_render.filter(ImageFilter.GaussianBlur(2)))
            mae=sum(ImageStat.Stat(diff).mean)/3
            assert mae<10,(i,mae)
            plots=[(round((im['bbox'][2]-im['bbox'][0])/72,2),
                    round((im['bbox'][3]-im['bbox'][1])/72,2)) for im in page.get_image_info()]
            stats.append({'stage':i,'native_math':expected[i],'picture_inches':plots,
                          'blurred_pdf_render_mae':round(mae,3)})
            final_tiles.append((native,f'{i:02d}  {TITLES[i-1]}'))
            pdf_tiles.append((pdf_render,f'{i:02d}  {TITLES[i-1]}'))
    contact_sheet(final_tiles,OUT/'Optimized_15_Slide_Preview.png')
    contact_sheet(pdf_tiles,QA/'PDF_15_Slide_Review.png')
    output={'slide_count':15,'pdf_page_count':15,'notes_parts':0,'dimensions_png':[1920,1080],
            'native_equation_count':sum(expected.values()),'pdf_fonts':sorted(pdf_fonts),
            'optimized_PPTX_sha256':sha(pptx),'optimized_PDF_sha256':sha(pdf),'original_files_unchanged':True,
            'stages':stats}
    (QA/'verification.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(f'Checked 15 slides, {sum(expected.values())} native equations, zero notes parts and no PDF font substitution.')
    print('Largest PNG/PDF blurred difference:',max(s['blurred_pdf_render_mae'] for s in stats),'/255')
    print('Original PPTX and PDF match their recorded SHA-256 hashes.')


if __name__=='__main__':
    main()
