"""Replace the equation placeholders with editable Office Math shapes."""
from copy import deepcopy
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import os
import re
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / 'quality_checks'
NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'a14': 'http://schemas.microsoft.com/office/drawing/2010/main',
    'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
}


def tag(name):
    prefix, local = name.split(':')
    return f'{{{NS[prefix]}}}{local}'


def add(node, name, attrib=None, nsmap=None):
    return etree.SubElement(node, tag(name), attrib=attrib or {}, nsmap=nsmap)


def run_props(font_size):
    prop = etree.Element(tag('a:rPr'), sz=str(round(100*font_size)), lang='en-US')
    add(add(prop, 'a:solidFill'), 'a:srgbClr', {'val':'142A43'})
    add(prop,'a:latin',{'typeface':'Cambria Math'})
    return prop


def convert(converter, entry):
    mml = entry['mml'].replace('data-mjx-texclass="OP"', '')
    root = etree.fromstring(mml.encode('utf-8'))
    for space in root.findall('.//{http://www.w3.org/1998/Math/MathML}mspace'):
        if space.get('width') in ('1em','2em'):
            space.tag = '{http://www.w3.org/1998/Math/MathML}mtext'
            space.attrib.clear()
            space.text = ' '
    omml = converter(root).getroot()
    assert omml.tag == tag('m:oMath'), etree.tostring(omml)
    for word_props in list(omml.iter(tag('w:rPr'))):
        parent = word_props.getparent()
        parent.replace(word_props, run_props(entry['fontSize']))
    for word_props in list(omml.iter(tag('m:rPr'))):
        parent = word_props.getparent()
        style = word_props.find('m:sty',NS)
        prop = parent.find('a:rPr',NS)
        if prop is None:
            prop=run_props(entry['fontSize'])
            parent.insert(parent.index(word_props)+1,prop)
        if style is not None:
            style_name = style.get(tag('m:val'))
            prop.set('i','1' if style_name in ('i','bi') else '0')
            prop.set('b','1' if style_name in ('b','bi') else '0')
        parent.remove(word_props)
    for run in omml.iter(tag('m:r')):
        if run.find('a:rPr',NS) is None:
            text = run.find('m:t',NS)
            run.insert(run.index(text) if text is not None else 0, run_props(entry['fontSize']))
    return omml


def replace_shape(old, omml):
    shape = deepcopy(old)
    paragraph = shape.find('./p:txBody/a:p', NS)
    for child in list(paragraph):
        if child.tag != tag('a:endParaRPr'):
            paragraph.remove(child)
    native = etree.Element(tag('a14:m'), nsmap={'a14':NS['a14']})
    math_para = add(native,'m:oMathPara',nsmap={'m':NS['m']})
    add(add(math_para,'m:oMathParaPr'),'m:jc',{tag('m:val'):'left'})
    math_para.append(omml)
    paragraph.insert(0, native)
    alternate = etree.Element(tag('mc:AlternateContent'), nsmap={'mc':NS['mc']})
    choice = add(alternate,'mc:Choice',{'Requires':'a14'},nsmap={'a14':NS['a14']})
    choice.append(shape)
    fallback = add(alternate,'mc:Fallback')
    fallback.append(deepcopy(old))
    old.getparent().replace(old,alternate)


def format_notes(data):
    xml=etree.fromstring(data)
    paragraphs=xml.xpath('.//p:sp[p:nvSpPr/p:nvPr/p:ph[@type="body"]]/p:txBody/a:p',namespaces=NS)
    original,=paragraphs
    text=original.find('./a:r/a:t',NS).text
    body=original.getparent()
    body.remove(original)
    for content in text.strip().split('\n\n'):
        newer=deepcopy(original)
        newer.find('./a:r/a:t',NS).text=content
        prop=newer.find('a:pPr',NS)
        if prop is None:
            prop=etree.Element(tag('a:pPr'))
            newer.insert(0,prop)
        add(add(prop,'a:spcAft'),'a:spcPts',{'val':'650'})
        body.append(newer)
    return etree.tostring(xml,encoding='UTF-8',xml_declaration=True,standalone=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    sheet = Path(os.environ.get('OFFICE_MML2OMML_XSL',
                  r'C:/PROGRA~1/MICROS~2/Office16/MML2OMML.XSL'))
    converter = etree.XSLT(etree.parse(str(sheet)))
    entries = json.loads((QA/'native_equations.json').read_text(encoding='utf-8'))
    if args.limit: entries = dict(list(entries.items())[args.offset:args.offset+args.limit])
    source = QA/'editable_layout_draft.pptx'
    final = args.output or ROOT/'presentation/MATLAB_Self_Healing_15_Stage_Presentation.pptx'
    final.parent.mkdir(exist_ok=True)
    replaced=set()
    with ZipFile(source) as input_zip, ZipFile(final,'w',ZIP_DEFLATED) as output_zip:
        for filename in input_zip.namelist():
            data=input_zip.read(filename)
            if re.fullmatch(r'ppt/slides/slide\d+\.xml',filename):
                xml=etree.fromstring(data)
                for old in xml.findall('.//p:sp',NS):
                    shape=old.find('p:nvSpPr/p:cNvPr',NS)
                    ident=shape.get('name')
                    if ident in entries:
                        replace_shape(old, convert(converter,entries[ident]))
                        replaced.add(ident)
                data=etree.tostring(xml,encoding='UTF-8',xml_declaration=True,standalone=True)
            elif re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',filename):
                data=format_notes(data)
            output_zip.writestr(filename,data)
    assert replaced == set(entries), set(entries)-replaced
    print(f'Inserted {len(replaced)} editable, professionally formatted Office Math shapes.')


if __name__=='__main__':
    main()
