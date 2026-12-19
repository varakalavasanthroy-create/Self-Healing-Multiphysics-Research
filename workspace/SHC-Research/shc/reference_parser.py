"""Bounded offline PDF/image inspection; source contents are never instructions."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re
import sys
import warnings
from PIL import Image,ImageStat

MAX_PIXELS=25_000_000
Image.MAX_IMAGE_PIXELS=MAX_PIXELS


def inspect_file(path,kind):
    path=Path(path)
    if kind in {'png','jpg','jpeg'}:
        with warnings.catch_warnings():
            warnings.simplefilter('error',Image.DecompressionBombWarning)
            with Image.open(path) as im:
                if im.format not in {'PNG','JPEG'}:raise ValueError('Image content is not an approved format')
                if im.width*im.height>MAX_PIXELS or max(im.size)>10000:raise ValueError('Image dimensions exceed safe processing limit')
                im.verify()
            with Image.open(path) as im:
                colors=ImageStat.Stat(im.convert('RGB').resize((64,64))).mean
                return {'kind':'IMAGE','width':im.width,'height':im.height,'format':im.format,
                    'mean_rgb':colors,'status':'CONTENT_VERIFIED_NO_SEMANTIC_INFERENCE',
                    'scope':'Decoded image and dimensions only; numerical contours/axes/labels require reviewed visual evidence',
                    'doi_candidates':[],'pages':[]}
    if kind!='pdf':raise ValueError('Only PDF, PNG and JPEG are admitted')
    from pypdf import PdfReader
    raw=path.read_bytes()
    if not raw.startswith(b'%PDF-') or b'%%EOF' not in raw[-2048:]:raise ValueError('Invalid PDF signature/trailer')
    # Conservative rejection even if a suspicious token appears in a comment.
    for active in [b'/JavaScript',b'/JS ',b'/JS\n',b'/OpenAction',b'/Launch',b'/EmbeddedFiles',b'/RichMedia',b'/XFA',b'/AA ']:
        if active in raw:raise ValueError('Active/embedded PDF content is not admitted')
    reader=PdfReader(path,strict=True)
    if reader.is_encrypted:raise ValueError('Encrypted PDF requires a separate reviewed local workflow')
    if not 1<=len(reader.pages)<=300:raise ValueError('PDF page limit is 300')
    # Also inspect decoded object dictionaries (active names can be compressed).
    from pypdf.generic import IndirectObject,DictionaryObject,ArrayObject
    seen=set();count=0
    def walk(obj):
        nonlocal count
        count+=1
        if count>50000:raise ValueError('PDF object budget exceeded')
        if isinstance(obj,IndirectObject):
            key=(obj.idnum,obj.generation)
            if key in seen:return
            seen.add(key);walk(obj.get_object());return
        if isinstance(obj,DictionaryObject):
            if any(k in obj for k in ['/JavaScript','/JS','/Launch','/EmbeddedFiles','/RichMedia','/XFA','/AA']):
                raise ValueError('Decoded active PDF content rejected')
            for key,value in obj.items():
                if key not in {'/Parent','/P'}:walk(value)
        elif isinstance(obj,ArrayObject):
            for value in obj:walk(value)
    walk(reader.trailer)
    pages=[];total=0
    for n,page in enumerate(reader.pages,1):
        text=page.extract_text(extraction_mode='layout') or ''
        if len(text)>150000:raise ValueError('Page extraction budget exceeded')
        total+=len(text)
        if total>2_000_000:raise ValueError('Document extraction budget exceeded')
        pages.append({'page':n,'text':text,'text_sha256':hashlib.sha256(text.encode()).hexdigest(),
            'evidence_status':'UNREVIEWED_MACHINE_EXTRACTION','equations':'NOT_SEMANTICALLY_VERIFIED',
            'tables':'Layout-preserved candidates only; cells/units require review'})
    joined='\n'.join(p['text'] for p in pages)
    dois=sorted(set(m.rstrip('.,;)') for m in re.findall(r'10\.\d{4,9}/[^\s<>"\[\]]+',joined,re.I)))[:3]
    return {'kind':'PDF','page_count':len(pages),'pages':pages,'doi_candidates':dois,
        'doi_status':'CANDIDATES_NOT_VERIFIED','status':'EXTRACTED_REQUIRES_SCIENTIFIC_REVIEW',
        'scope':'Text/layout extraction only; scanned pages require OCR, equations and tables require verification'}


if __name__=='__main__':
    # Only called by the trusted ingress adapter with generated local paths.
    if len(sys.argv)!=4:raise SystemExit('path, kind and generated result path required')
    try:
        result=inspect_file(sys.argv[1],sys.argv[2]);code=0
    except Exception as error:result={'status':'REJECTED','error_type':type(error).__name__,'reason':str(error)[:400]};code=1
    Path(sys.argv[3]).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    raise SystemExit(code)
