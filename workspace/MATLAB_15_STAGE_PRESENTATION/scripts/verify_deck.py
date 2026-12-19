"""Check the source-linked claims, PPTX structure, native export and PDF layout."""
from collections import Counter
from math import degrees, isclose, pi, sqrt
from pathlib import Path
from zipfile import ZipFile
import csv
import json
import re
import unicodedata

from lxml import etree
import pymupdf as fitz
from PIL import Image, ImageChops, ImageFilter, ImageStat

from inspect_inputs import OUT, WORK, RUN, IMPORTED, contact, sha
from insert_office_math import NS

STEM = 'MATLAB_Self_Healing_15_Stage_Presentation'
PPTX = OUT / 'presentation' / f'{STEM}.pptx'
PDF = OUT / 'presentation' / f'{STEM}.pdf'
QA = OUT / 'quality_checks'
SM = OUT / 'source_mapping'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as fd:
        return list(csv.DictReader(fd))


def check_claims():
    cfg = RUN/'source_snapshot/engineering_enhancement/corrected_model/config/ProjectConfig.m'
    text = cfg.read_text(encoding='utf-8')
    def param(name):
        return float(re.search(r'^\s*'+name+r'\s+[^=\n]+=\s*([0-9.e+-]+)',text,re.M)[1])
    d,h = param('capsuleDiameter'),param('shellThickness')
    assert [d*1e6,h*1e6] == [40.28,2.38]
    assert [round(d/2e-6,2),round((d/2-h)*1e6,2)] == [20.14,17.76]
    assert [param(k)/1e9 for k in ('matrixE','shellE','coreBulkModulus')] == [3.4,3.12,1.5]
    ki,r = param('matrixKIc')*param('loadRatioKIoverKIc'),param('capsuleDistanceOverD')*d
    assert [round(ki/1e6,4),round(r*1e6,1),round(ki/sqrt(2*pi*r)/1e6,2)] == [0.4213,201.4,11.84]

    v=read_json(RUN/'verification/desktop_verification.json')
    end=read_json(RUN/'phase18_report.json')
    passed=sum(value['passed'] for value in v.values() if isinstance(value,dict) and 'passed' in value)
    assert passed+end['orchestrationTests']['passed']==92
    assert len(end['phases'])==18 and end['status']=='ALL_18_SOFTWARE_PHASES_EXECUTED'
    assert len(v['optionalExcludedTests'])==2
    assert any(x.get('Simulink')=='NOT_EXECUTED_TOOLBOX_UNAVAILABLE' for x in end['phases']) or (
        "result.Simulink='NOT_EXECUTED_TOOLBOX_UNAVAILABLE'" in (WORK/'SHC-Research/matlab/runDesktop18Phases.m').read_text(encoding='utf-8'))

    uq = IMPORTED/'08_uncertainty_sensitivity_reliability'
    sample=read_csv(uq/'p7_monteCarloConvergence.csv')[-1]
    assert int(sample['sampleCount'])==100000
    assert round(float(sample['meanDiameter'])*1e6,4)==40.2036
    assert round(float(sample['ci95HalfWidth'])*1e6,5)==0.06205
    assert round(float(sample['sampleCorrelation']),3)==0.589
    first = {x['parameter']:float(x['totalOrder']) for x in read_csv(uq/'p10_sobol.csv')}
    morris = {x['parameter']:float(x['muStar']) for x in read_csv(uq/'p10_morris.csv')}
    shell_names=('shellWeibullM','shellSigma0')
    assert tuple(format(first[x],'.7f') for x in shell_names)==('0.8619875','0.5974154')
    assert tuple(format(morris[x],'.5f') for x in shell_names[::-1])==('0.04443','0.03307')

    archive_rows=read_csv(IMPORTED/'09_optimization_engineering_design/gridSearch.csv')
    archive_row=min(archive_rows,key=lambda x:float(x['objective']))
    assert round(float(archive_row['diameter'])*1e6,4)==76.3636
    assert round(float(archive_row['thickness'])*1e6,1)==6.0 and float(archive_row['numberDensity'])==2e11
    assert format(float(archive_row['objective']),'.10f')=='-0.0007198022'
    rows=read_csv(RUN/'phase_17/conditional_candidates.csv')
    row=min((x for x in rows if int(x['geometryEligible'])),key=lambda x:float(x['objective']))
    assert len(rows)==27 and len(read_csv(RUN/'phase_17/conditional_pareto.csv'))==6
    assert [round(float(row[key])*1e6,1) for key in ('diameter_m','thickness_m')]==[60.0,7.2]
    assert float(row['density_m3'])==1e11 and format(float(row['objective']),'.10f')=='-0.0006293867'

    fit=read_json(RUN/'phase_11/synthetic_fit_oracle.json')
    assert fit['exactCount']==240 and not fit['rightCount'] and not fit['intervalCount']
    assert format(fit['sigma0_Pa']/1e6,'.7f')=='119.9955024' and format(fit['m'],'.9f')=='4.012323834'
    cure=read_json(RUN/'phase_13/phase_summary.json')
    assert isclose(cure['propagationEffective_s_inv'],1e-3,rel_tol=1e-8)
    assert isclose(cure['networkEffective_s_inv'],5e-4,rel_tol=1e-8)
    held=read_json(RUN/'phase_18/phase_summary.json')
    assert held['count']==40
    assert [format(held[x],'.5e') for x in ('RMSE','MAE','meanAbsoluteRelativeError')]==[
        '1.41607e-11','1.29594e-11','2.21358e-11']

    fields=read_csv(WORK/'MATLAB_ONLY_REPORT/SAVED_SHELL_FIELDS.csv')
    for name,stress,angle in (('local','16.8008718',0),('remote','5.5828891',90)):
        col=name+'_peak_principal_Pa'
        row=max(fields,key=lambda x:float(x[col]))
        assert format(float(row[col])/1e6,'.7f')==stress
        assert isclose(degrees(float(row['theta_rad'])),angle,abs_tol=1e-5)
        assert format(float(row['radius_m'])/(d/2),'.7f')=='0.8818272'
    array_index=read_csv(WORK/'MATLAB_ONLY_REPORT/SAVED_MAT_ARRAY_INDEX.csv')
    phase_four={record['hdf5_field']:record['max'] for record in array_index if record['phase']=='4'}
    assert format(float(phase_four['/result/shell/corePressure'])/1e6,'.7f')=='-7.3173277'
    assert format(float(phase_four['/result/limits/continuityResidual']),'.2e')=='5.96e-16'
    assert format(float(phase_four['/result/limits/legendreResidual']),'.2e')=='2.10e-16'
    assert format(float(phase_four['/result/remote/deviatoric/conditionNumberRaw']),'.2e')=='4.43e+10'
    assert format(float(phase_four['/result/remote/deviatoric/conditionNumber']),'.2f')=='27.24'
    frozen=read_csv(IMPORTED/'10_final_verification_validation_handover/frozen_benchmark_crosscheck.csv')
    assert len(frozen)==4 and all(float(x['relError'])<5e-4 for x in frozen)


def normalized(text):
    normal=unicodedata.normalize('NFKC',text)
    return re.sub(r'\s+','',normal).casefold()


def main():
    check_claims()
    mapping=read_json(SM/'Equation_Figure_Mapping.json')
    manifest=read_json(SM/'Presentation_Source_Manifest.json')
    kernels={v['role']:v['sha256'] for v in manifest['function_source_variants']['threeRegionModeKernels']}
    assert kernels['working_corrected_model']==kernels['accepted_desktop_corrected_snapshot']
    assert kernels['imported_archive_corrected_model']!=kernels['accepted_desktop_corrected_snapshot']
    entries=read_json(QA/'native_equations.json')
    claims=[n for row in mapping for n in row['equation_numbers']]
    assert claims==list(range(1,33))
    assert [m['slide_number'] for m in mapping]==list(range(1,16))
    assert len({row['slide_number'] for row in read_csv(SM/'Equation_Figure_Mapping.csv')})==15
    expected=Counter(row['slide'] for row in entries.values())
    notes_words, stats, power_tiles, pdf_tiles = [], [], [], []
    qa_pdf=QA/'pdf_render'
    qa_pdf.mkdir(exist_ok=True)
    with ZipFile(PPTX) as z, fitz.open(PDF) as pdf:
        embeds={sha_bytes(z.read(name)) for name in z.namelist() if name.startswith('ppt/media/')}
        assert len([n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)])==len(pdf)==15
        for i,(m,page) in enumerate(zip(mapping,pdf),1):
            for record in m['numerical_source_files']:
                assert sha(WORK/record['path'])==record['sha256']
            xml=etree.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
            source_text=' '.join(xml.xpath('.//a:t/text()',namespaces=NS))
            title=m['stage_title'].split(' — ',1)[1]
            assert title in source_text and 'MATLAB_ENGINEERING_REPORT.pdf' in source_text
            assert normalized(title) in normalized(page.get_text())
            assert f'STAGE {i:02d}' in source_text
            assert len(xml.xpath('.//a14:m',namespaces=NS))==expected[i]
            assert not xml.xpath('.//m:rPr',namespaces=NS)
            n=etree.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
            note=' '.join(n.xpath('.//p:sp[p:nvSpPr/p:nvPr/p:ph[@type="body"]]//a:t/text()',namespaces=NS))
            word_count=len(note.split('Sources:')[0].split())
            assert 120<=word_count<=250,(i,word_count)
            notes_words.append(word_count)
            has_original=False
            for a in m['figures']:
                if a.get('prepared_image'):
                    assert sha(OUT/a['prepared_image'])==a['image_sha256'] in embeds
                    assert f'ti.pdf p. {a["atlas_page_number"]}' in source_text
                    assert a['original_source_figure_filename'] in source_text
                    has_original=True
            if has_original:
                assert xml.xpath('./p:cSld/p:spTree/p:pic',namespaces=NS)
            else:
                assert i in (2,12) and len(xml.xpath('./p:cSld/p:spTree/p:sp',namespaces=NS))>24
            assert tuple(page.rect)==(0,0,960,540)
            assert len(page.get_text().strip())>250
            # PowerPoint exports identical slide geometry in two formats. As native and
            # PDF rasterizers antialias glyphs differently, compare blurred RGB images too.
            image=Image.open(OUT/'rendered_slides'/f'slide-{i:02d}.png').convert('RGB')
            assert image.size==(1920,1080)
            pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
            raster=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            raster.save(qa_pdf/f'pdf-{i:02d}.png')
            blurred=ImageChops.difference(image.filter(ImageFilter.GaussianBlur(2)),
                                         raster.filter(ImageFilter.GaussianBlur(2)))
            mean=sum(ImageStat.Stat(blurred).mean)/3
            assert mean<10.0,(i,mean)
            stats.append({'stage':i,'note_words':word_count,'native_math_shapes':expected[i],
                          'png_pdf_blurred_rgb_mae_0_to_255':round(mean,3),
                          'visual_ids':[a['id'] for a in m['figures']]})
            power_tiles.append((image,f'{i:02d}   {title}'))
            pdf_tiles.append((raster,f'{i:02d}   {title}'))
    contact(power_tiles,OUT/'Presentation_Contact_Sheet.png',3,(640,385))
    contact(pdf_tiles,QA/'pdf_contact_sheet.jpg',3,(640,385))
    result={'PPTX_sha256':sha(PPTX),'PDF_sha256':sha(PDF),'PPTX_slide_count':15,'PDF_page_count':15,
            'PPTX_render_size':[1920,1080],'native_equation_shape_count':sum(expected.values()),
            'notes_word_range':[min(notes_words),max(notes_words)],'stages':stats}
    (QA/'presentation_qc.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(f'Checked all 15 stages. Found {sum(expected.values())} native math shapes and {min(notes_words)}–{max(notes_words)} note words per slide.')
    print(f'PDF versus PowerPoint 1080p renders: worst blurred mean RGB difference {max(d["png_pdf_blurred_rgb_mae_0_to_255"] for d in stats):.3f}/255.')
    print('Verified source result rounding, actual slide imagery and file hashes.')


def sha_bytes(data):
    import hashlib
    return hashlib.sha256(data).hexdigest()


if __name__=='__main__':
    main()
