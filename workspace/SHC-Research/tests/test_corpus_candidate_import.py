import importlib.util
from pathlib import Path
import pytest
spec=importlib.util.spec_from_file_location('corpus_import',Path(__file__).resolve().parents[1]/'scripts/index_corpus_drafts.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_no_numeric_value_or_approval_is_inferred_from_exact_text():
    member={'doc_id':'D01','f_id':'F01','derivative_document_id':'DOC_abc','derivative_path':'local.txt','derivative_sha256':'abc'}
    quote='The shell modulus was unknown.'
    chunk={'status':'NEEDS_REVIEW','pin':{'source_sha256':'abc'},'draft':{'verified_excerpts':[{'start_character':0,'end_character':len(quote),'quote':quote,'topic':'mechanics'}]}}
    r=m.verified_candidates(member,chunk,quote)[0]
    assert r['value'] is None and r['unit']=='UNKNOWN' and r['target_transfer']=='NOT_APPROVED'
    with pytest.raises(ValueError):m.verified_candidates(member,chunk,'Fabricated replacement')

def test_unfinished_chunk_is_never_an_evidence_candidate():
    assert m.verified_candidates({}, {'status':'STARTED'},'text')==[]
