"""Move editable drawing objects into the default Office layouts and add Office Math."""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import os
from posixpath import basename

from lxml import etree

OUT=Path(__file__).resolve().parents[1]
QA=OUT/'quality_checks'
NS={
    'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm':'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'a14':'http://schemas.microsoft.com/office/drawing/2010/main',
    'mc':'http://schemas.openxmlformats.org/markup-compatibility/2006',
    'rel':'http://schemas.openxmlformats.org/package/2006/relationships',
    'ct':'http://schemas.openxmlformats.org/package/2006/content-types',
    'dc':'http://purl.org/dc/elements/1.1/',
}


def tag(name):
    prefix,local=name.split(':')
    return f'{{{NS[prefix]}}}{local}'


def add(node,name,props=None,nsmap=None):
    return etree.SubElement(node,tag(name),attrib=props or {},nsmap=nsmap)


def serial(xml):
    return etree.tostring(xml,encoding='UTF-8',xml_declaration=True,standalone=True)


def run_props(size):
    run=etree.Element(tag('a:rPr'),sz=str(round(100*size)),lang='en-US')
    add(add(run,'a:solidFill'),'a:srgbClr',{'val':'000000'})
    add(run,'a:latin',{'typeface':'Cambria Math'})
    return run


def drawing_math(converter,entry):
    mml=etree.fromstring(entry['mml'].encode('utf-8'))
    mml_namespace='{http://www.w3.org/1998/Math/MathML}'
    for accent in mml.findall('.//'+mml_namespace+'mover'):
        if len(accent)==2 and accent[1].text in ('˙','^','ˆ','¯','˜'):
            accent.set('accent','true')
    for space in mml.findall('.//'+mml_namespace+'mspace'):
        if space.get('width') in ('1em','2em'):
            space.tag='{http://www.w3.org/1998/Math/MathML}mtext'
            space.text=' ' if space.get('width')=='1em' else '  '
            space.attrib.clear()
    omml=converter(mml).getroot()
    assert omml.tag==tag('m:oMath')
    size=entry['fontSize']
    for item in list(omml.iter(tag('w:rPr'))):
        item.getparent().replace(item,run_props(size))
    for omml_style in list(omml.iter(tag('m:rPr'))):
        parent=omml_style.getparent()
        run=parent.find('a:rPr',NS)
        if run is None:
            run=run_props(size)
            parent.insert(parent.index(omml_style)+1,run)
        sty=omml_style.find('m:sty',NS)
        if sty is not None:
            style=sty.get(tag('m:val'))
            run.set('i','1' if style in ('i','bi') else '0')
            run.set('b','1' if style in ('b','bi') else '0')
        parent.remove(omml_style)
    for run in omml.iter(tag('m:r')):
        if run.find('a:rPr',NS) is None:
            run.insert(0,run_props(size))
    return omml


def equation_shape(old,omml,align):
    native=deepcopy(old)
    para=native.find('./p:txBody/a:p',NS)
    for child in list(para):
        if child.tag!=tag('a:endParaRPr'):
            para.remove(child)
    math=etree.Element(tag('a14:m'),nsmap={'a14':NS['a14']})
    opara=add(math,'m:oMathPara',nsmap={'m':NS['m']})
    add(add(opara,'m:oMathParaPr'),'m:jc',{tag('m:val'):'centerGroup' if align=='center' else 'left'})
    opara.append(omml)
    para.insert(0,math)
    alternate=etree.Element(tag('mc:AlternateContent'),nsmap={'mc':NS['mc']})
    add(alternate,'mc:Choice',{'Requires':'a14'},nsmap={'a14':NS['a14']}).append(native)
    add(alternate,'mc:Fallback').append(old)
    return alternate


def placeholders(tree):
    found={}
    for ph in tree.xpath('./p:sp/p:nvSpPr/p:nvPr/p:ph',namespaces=NS):
        if ph.get('type') in ('title','ctrTitle'):
            found['TITLE']=deepcopy(ph)
        elif ph.get('type')=='subTitle':
            found['SUBTITLE']=deepcopy(ph)
    return found


def main():
    xsl=os.environ.get('OFFICE_MML2OMML_XSL',r'C:/PROGRA~1/MICROS~2/Office16/MML2OMML.XSL')
    converter=etree.XSLT(etree.parse(xsl))
    equations=json.loads((QA/'equations.json').read_text(encoding='utf-8'))
    result=OUT/'MATLAB_Self_Healing_15_Stage_Optimized.pptx'
    seen=set()
    patches={}
    with ZipFile(QA/'office_template.pptx') as template, ZipFile(QA/'editable_layout.pptx') as draft:
        for index in range(1,16):
            slide_file=f'ppt/slides/slide{index}.xml'
            rel_file=f'ppt/slides/_rels/slide{index}.xml.rels'
            target=etree.fromstring(template.read(slide_file))
            incoming=etree.fromstring(draft.read(slide_file))
            rels=etree.fromstring(template.read(rel_file))
            d_rels=etree.fromstring(draft.read(rel_file))
            mapped={}
            for node in d_rels:
                if not node.get('Type').endswith('/image'):
                    continue
                identifier='rId'+str(len(rels)+1)
                name=basename(node.get('Target'))
                mapped[node.get('Id')]=identifier
                add(rels,'rel:Relationship',{'Id':identifier,'Type':node.get('Type'),'Target':'../media/'+name})
                patches['ppt/media/'+name]=draft.read('ppt/media/'+name)
            src=deepcopy(incoming.find('p:cSld/p:spTree',NS))
            tree=target.find('p:cSld/p:spTree',NS)
            ph=placeholders(tree)
            assert 'TITLE' in ph,(index,ph)
            for child in list(src):
                if child.tag==tag('p:pic'):
                    for blip in child.findall('.//a:blip',NS):
                        blip.set(tag('r:embed'),mapped[blip.get(tag('r:embed'))])
                elif child.tag==tag('p:sp'):
                    name=child.find('p:nvSpPr/p:cNvPr',NS).get('name')
                    if name in ph:
                        child.find('p:nvSpPr/p:nvPr',NS).append(ph[name])
                        box=child.find('p:nvSpPr/p:cNvSpPr',NS)
                        if 'txBox' in box.attrib:
                            del box.attrib['txBox']
                    elif name in equations:
                        entry=equations[name]
                        insert=equation_shape(deepcopy(child),drawing_math(converter,entry),entry['align'])
                        src.replace(child,insert)
                        seen.add(name)
            csld=target.find('p:cSld',NS)
            csld.replace(tree,src)
            csld.insert(0,deepcopy(incoming.find('p:cSld/p:bg',NS)))
            patches[slide_file]=serial(target)
            patches[rel_file]=serial(rels)
        assert seen==set(equations)
        types=etree.fromstring(template.read('[Content_Types].xml'))
        extensions={d.get('Extension') for d in types if d.tag==tag('ct:Default')}
        for e,mime in {'png':'image/png','jpeg':'image/jpeg','jpg':'image/jpeg'}.items():
            if e not in extensions and any(n.endswith('.'+e) for n in patches):
                add(types,'ct:Default',{'Extension':e,'ContentType':mime})
        patches['[Content_Types].xml']=serial(types)
        properties=etree.fromstring(template.read('docProps/core.xml'))
        for key,value in {'title':'Self-Healing Microcapsule Composites',
                          'subject':'MATLAB-based analysis and optimization'}.items():
            node=properties.find('dc:'+key,NS)
            if node is None:
                node=add(properties,'dc:'+key,nsmap={'dc':NS['dc']})
            node.text=value
        patches['docProps/core.xml']=serial(properties)
        with ZipFile(result,'w',ZIP_DEFLATED,compresslevel=5) as final:
            for name in template.namelist():
                assert 'notesSlide' not in name
                final.writestr(name,patches.pop(name,template.read(name)))
            for name,data in patches.items():
                final.writestr(name,data)
    print(f'Assembled Office template with 15 built-in layouts and {len(seen)} native equation objects.')


if __name__=='__main__':
    main()
