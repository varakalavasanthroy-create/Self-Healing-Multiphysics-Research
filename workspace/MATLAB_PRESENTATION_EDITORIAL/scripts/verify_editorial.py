"""Check the editorial diff and PowerPoint/PDF renders against the optimized deck."""
from pathlib import Path
from zipfile import ZipFile
import json
import re
import unicodedata

import pymupdf as fitz
from lxml import etree
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

from apply_editorial import OUT, ORIGINAL, SOURCE, STEM, NS, approved_edits, digest, read


def norm(text):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',text)).casefold()


def sheet(images,target,columns=3,width=640,height=380):
    rows=(len(images)+columns-1)//columns
    canvas=Image.new('RGB',(width*columns,height*rows),'#eeeeee')
    font=ImageFont.truetype('times.ttf',16)
    draw=ImageDraw.Draw(canvas)
    for i,(page,label) in enumerate(images):
        x=(i%columns)*width
        y=(i//columns)*height
        page.thumbnail((width-14,height-25),Image.Resampling.LANCZOS)
        canvas.paste(page,(x+(width-page.width)//2,y+5))
        draw.text((x+11,y+height-22),label,fill='black',font=font)
    canvas.save(target)


def main():
    final=OUT/(STEM+'.pptx')
    pdf=OUT/(STEM+'.pdf')
    edits=approved_edits()
    mapping=read(ORIGINAL/'Figure_Source_Manifest.json')['mapping']
    source_receipt=read(ORIGINAL/'quality_checks/verification.json')
    assert digest(SOURCE)==source_receipt['optimized_PPTX_sha256']
    assert digest(ORIGINAL/'MATLAB_Self_Healing_15_Stage_Optimized.pdf')==source_receipt['optimized_PDF_sha256']
    tiles=[]
    count=0
    text_boxes={}
    visible_changes=[]
    pdf_native_differences=[]
    exterior_differences=[]
    with ZipFile(SOURCE) as old, ZipFile(final) as new, fitz.open(pdf) as pdfdoc:
        assert set(old.namelist())==set(new.namelist())
        assert new.testzip() is None
        assert len(pdfdoc)==15 and not any('notesSlide' in n or 'notesMaster' in n for n in new.namelist())
        page_size=etree.fromstring(new.read('ppt/presentation.xml')).find('p:sldSz',NS)
        sx=1920/int(page_size.get('cx'))
        sy=1080/int(page_size.get('cy'))
        for name in new.namelist():
            match=re.fullmatch(r'ppt/slides/slide(\d+)\.xml',name)
            new_data=new.read(name)
            old_data=old.read(name)
            if not match:
                assert new_data==old_data,name
                continue
            i=int(match[1])
            oldslide=etree.fromstring(old_data)
            newslide=etree.fromstring(new_data)
            count+=len(newslide.xpath('.//m:oMath',namespaces=NS))
            # Reverse the approved replacements in memory. The resulting slide XML
            # must match the baseline in every other respect, including equation runs.
            for e in edits:
                if e['stage']!=i: continue
                shape=newslide.xpath('.//p:sp/p:txBody//a:t[text()=$after]',namespaces=NS,after=e['after'])
                assert len(shape)==1,(i,e['id'])
                transform=shape[0].xpath('ancestor::p:sp/p:spPr/a:xfrm',namespaces=NS)[0]
                offset=transform.find('a:off',NS)
                extent=transform.find('a:ext',NS)
                x,y=int(offset.get('x')),int(offset.get('y'))
                width,height=int(extent.get('cx')),int(extent.get('cy'))
                text_boxes.setdefault(i,[]).append((round(x*sx)-4,round(y*sy)-4,
                                                    round((x+width)*sx)+4,round((y+height)*sy)+4))
                shape[0].text=e['before']
                assert norm(e['after']) in norm(pdfdoc[i-1].get_text()),(i,e['after'])
            assert etree.tostring(newslide,method='c14n')==etree.tostring(oldslide,method='c14n'),name
        assert count==52
        for i,page in enumerate(pdfdoc,1):
            assert tuple(page.rect)==(0,0,960,540)
            fonts={n[3] for n in pdfdoc.get_page_fonts(i-1)}
            assert all('TimesNewRoman' in r or 'CambriaMath' in r for r in fonts),fonts
            image=Image.open(OUT/'rendered_slides'/f'slide-{i:02d}.png').convert('RGB')
            assert image.size==(1920,1080)
            baseline=Image.open(ORIGINAL/'rendered_slides'/f'slide-{i:02d}.png').convert('RGB')
            diff=ImageChops.difference(baseline,image)
            mask=Image.new('L',image.size,255)
            for box in text_boxes.get(i,[]):
                ImageDraw.Draw(mask).rectangle(box,fill=0)
            mask=mask.convert('RGB')
            outside=ImageChops.multiply(diff,mask)
            interior=ImageChops.multiply(diff,ImageChops.invert(mask))
            if interior.getbbox():
                visible_changes.append(i)
            exterior_mae=round(sum(ImageStat.Stat(outside.filter(ImageFilter.GaussianBlur(2))).mean)/3,3)
            assert exterior_mae<.35,(i,exterior_mae)
            exterior_differences.append(exterior_mae)
            raster=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
            pdf_image=Image.frombytes('RGB',(raster.width,raster.height),raster.samples)
            pdf_diff=ImageChops.difference(image.filter(ImageFilter.GaussianBlur(2)),
                                           pdf_image.filter(ImageFilter.GaussianBlur(2)))
            mean_delta=round(sum(ImageStat.Stat(pdf_diff).mean)/3,3)
            assert mean_delta<3,(i,mean_delta)
            pdf_native_differences.append(mean_delta)
            tiles.append((image,f'{i:02d}  {mapping[i-1]["title"]}'))
    assert visible_changes==sorted(text_boxes)
    sheet(tiles,OUT/'Editorial_15_Slide_Preview.png')
    result={'slide_count':15,'pdf_pages':15,'native_equations':count,'notes_parts':0,
            'approved_edits':len(edits),'edited_slides':visible_changes,
            'baseline_vs_native_max_mean_blurred_raster_difference_outside_edited_text_0_to_255':max(exterior_differences),
            'pdf_vs_native_max_mean_blurred_raster_difference_0_to_255':max(pdf_native_differences),
            'unchanged_optimized_deck':digest(SOURCE),'editorial_pptx_sha256':digest(final),
            'editorial_pdf_sha256':digest(pdf)}
    (OUT/'Editorial_Quality_Checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Verified 15 slides, no speaker notes and identical artwork, citations and equation XML.')


if __name__=='__main__':
    main()
