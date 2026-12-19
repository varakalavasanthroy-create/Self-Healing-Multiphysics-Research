"""Apply approved wording edits to a separate copy of the editable PowerPoint."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import json
import re

from lxml import etree

OUT=Path(__file__).resolve().parents[1]
ORIGINAL=OUT.parent/'MATLAB_PRESENTATION_OPTIMIZED'
SOURCE=ORIGINAL/'MATLAB_Self_Healing_15_Stage_Optimized.pptx'
STEM='MATLAB_Self_Healing_15_Stage_Editorial'
BASELINE=OUT/'scripts/editorial_inputs.json'
APPROVED=OUT/'Approved_Editorial_Changes.json'
NS={
    'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
    'm':'http://schemas.openxmlformats.org/officeDocument/2006/math',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def approved_edits():
    before={value['id']:value for value in read(BASELINE)}
    edits=read(APPROVED)
    assert len({edit['id'] for edit in edits})==len(edits)
    return [{**before[edit['id']],**edit} for edit in edits]


def main():
    changes=approved_edits()
    final=OUT/(STEM+'.pptx')
    used=Counter()
    source_hash=digest(SOURCE)
    with ZipFile(SOURCE) as input_deck, ZipFile(final,'w',ZIP_DEFLATED,compresslevel=5) as output_deck:
        for name in input_deck.namelist():
            data=input_deck.read(name)
            page=re.fullmatch(r'ppt/slides/slide(\d+)\.xml',name)
            edits=[edit for edit in changes if page and edit['stage']==int(page[1])]
            if edits:
                slide=etree.fromstring(data)
                for edit in edits:
                    matches=slide.xpath('.//p:sp/p:txBody//a:t[text()=$before]',namespaces=NS,before=edit['before'])
                    assert len(matches)==1,(edit['id'],len(matches))
                    assert re.findall(r'\d+(?:\.\d+)?',edit['before'])==re.findall(r'\d+(?:\.\d+)?',edit['after'])
                    matches[0].text=edit['after']
                    used[edit['id']]+=1
                data=etree.tostring(slide,encoding='UTF-8',xml_declaration=True,standalone=True)
            output_deck.writestr(name,data)
    assert set(used)=={edit['id'] for edit in changes} and max(used.values())==1
    assert digest(SOURCE)==source_hash
    print(f'Applied {len(used)} approved edits to {len({row["stage"] for row in changes})} slides.')


if __name__=='__main__':
    main()
