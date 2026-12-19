"""Preserve Times New Roman and native editable equation typography in OOXML."""
from pathlib import Path
import json, zipfile, re
import lxml.etree as E

ROOT=Path(__file__).resolve().parents[2]
BUILD=ROOT/'build'/'seminar_revised'
NS={'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
def q(n):
    k,s=n.split(':');return '{'+NS[k]+'}'+s
def black(rp):
    for e in list(rp):
        if e.tag in [q('a:solidFill'),q('a:gradFill')]:rp.remove(e)
    sf=E.SubElement(rp,q('a:solidFill'));E.SubElement(sf,q('a:srgbClr'),{'val':'000000'})
    for tag in ['a:latin','a:ea','a:cs']:
        el=rp.find(tag,NS)
        if el is None:el=E.SubElement(rp,q(tag))
        el.set('typeface','Times New Roman')
    # ECMA-376 CT_TextCharacterProperties child order: fill before fonts, then hyperlinks.
    order=['ln','noFill','solidFill','gradFill','blipFill','pattFill','grpFill','effectLst','effectDag','highlight','uLnTx','uLn','uFillTx','uFill','latin','ea','cs','sym','hlinkClick','hlinkMouseOver','rtl','extLst']
    for el in sorted(list(rp),key=lambda e:order.index(E.QName(e).localname) if E.QName(e).localname in order else 999):rp.remove(el);rp.append(el)

eqs=json.loads((BUILD/'equations.json').read_text())
by_slide={}
for eq in eqs:by_slide.setdefault(eq['slide'],[]).append(eq)
target=BUILD/'typography_prepared.pptx'
with zipfile.ZipFile(BUILD/'candidate.pptx') as zi,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as zo:
    for name in zi.namelist():
        if name.startswith('ppt/notesSlides/') or name.startswith('ppt/notesMasters/'):continue
        raw=zi.read(name)
        if name=='ppt/theme/theme1.xml':
            with zipfile.ZipFile(ROOT/'MATLAB_PRESENTATION_MATLAB_IMAGES'/'MATLAB_Self_Healing_15_Stage_Original_Figures.pptx') as template:
                raw=template.read('ppt/theme/theme1.xml')
        if name.endswith('.rels'):
            rt=E.fromstring(raw)
            for relationship in list(rt):
                if relationship.get('Type','').endswith(('/notesSlide','/notesMaster')):rt.remove(relationship)
            raw=E.tostring(rt,encoding='utf-8',xml_declaration=True)
        if name.endswith('.xml'):
            try:root=E.fromstring(raw)
            except E.ParseError:zo.writestr(name,raw);continue
            if name=='[Content_Types].xml':
                for ct in list(root):
                    if '/notesSlides/' in ct.get('PartName','') or '/notesMasters/' in ct.get('PartName',''):root.remove(ct)
            if name=='ppt/presentation.xml':
                for nm in root.findall('p:notesMasterIdLst',NS):root.remove(nm)
            for e in root.iter():
                if e.tag in [q('a:latin'),q('a:ea'),q('a:cs')]:e.set('typeface','Times New Roman')
                if e.tag in [q('a:rPr'),q('a:defRPr'),q('a:endParaRPr')]:black(e)
            m=re.fullmatch(r'ppt/slides/slide(\d+)\.xml',name)
            if m:
                n=int(m.group(1))
                for shape in root.findall('.//p:sp',NS):
                    cn=shape.find('p:nvSpPr/p:cNvPr',NS)
                    if cn is None:continue
                    nm=cn.get('name','')
                    if nm.startswith('Reference_'):
                        for para in shape.findall('.//a:p',NS):
                            pp=para.find('a:pPr',NS)
                            if pp is None:pp=E.Element(q('a:pPr'));para.insert(0,pp)
                            for old in pp.findall('a:lnSpc',NS):pp.remove(old)
                            spacing=E.Element(q('a:lnSpc'));E.SubElement(spacing,q('a:spcPts'),{'val':'2200'});pp.insert(0,spacing)
                    for eq in by_slide.get(n,[]):
                        if eq['name']!=nm:continue
                        tx=shape.find('p:txBody',NS)
                        for el in list(tx):
                            if el.tag==q('a:p'):tx.remove(el)
                        para=E.SubElement(tx,q('a:p'))
                        pp=E.SubElement(para,q('a:pPr'),{'algn':'l'})
                        dr=E.SubElement(pp,q('a:defRPr'),{'sz':str(eq['pt']*100)});black(dr)
                        for run in eq['runs']:
                            rr=E.SubElement(para,q('a:r'))
                            props={'sz':str(round(eq['pt']*100*(.7 if run.get('sub') or run.get('sup') else 1))), 'b':'0'}
                            if run.get('sub'):props['baseline']='-25000'
                            if run.get('sup'):props['baseline']='30000'
                            if run.get('italic'):props['i']='1'
                            rp=E.SubElement(rr,q('a:rPr'),props);black(rp)
                            tt=E.SubElement(rr,q('a:t'));tt.text=run['text']
                    if nm in ['Aim','Method','Findings','Problem','Objectives'] or nm.startswith('Scope'):
                        rr=shape.find('.//a:r',NS)
                        if rr is not None:
                            rp=rr.find('a:rPr',NS)
                            if rp is None:rp=E.SubElement(rr,q('a:rPr'))
                            rp.set('b','1')
                for ext in root.findall('.//p:transition',NS)+root.findall('.//p:timing',NS):root.remove(ext)
            # Keep hyperlinks operational and monochrome through the theme too.
            for tag in ['hlink','folHlink']:
                for hl in root.findall('.//a:'+tag,NS):
                    for el in list(hl):hl.remove(el)
                    E.SubElement(hl,q('a:srgbClr'),{'val':'000000'})
            raw=E.tostring(root,encoding='utf-8',xml_declaration=True)
        zo.writestr(name,raw)
print(target)
