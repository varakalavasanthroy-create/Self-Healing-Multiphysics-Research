import pytest
from shc.corpus_review import chunks,checked_draft

def test_chunk_coverage_has_no_omissions_or_duplications():
    text='scientific text \n'*1500
    c=chunks(text)
    assert ''.join(x['text'] for x in c)==text
    assert all(c[i]['end']==c[i+1]['start'] for i in range(len(c)-1))
    assert c[-1]['end']==len(text)

def test_hallucinated_quote_is_not_evidence():
    r=checked_draft({'summary':'unverified','excerpts':[{'quote':'Invented modulus is 100 GPa','topic':'mechanics'}]},'Actual modulus is unknown',0)
    assert r['verified_excerpts']==[] and len(r['rejected_excerpts'])==1

def test_exact_quote_keeps_offsets_without_promoting_scientific_status():
    s='Header. The specimen material was not identified. End.'
    q='The specimen material was not identified.'
    r=checked_draft({'summary':'x','excerpts':[{'quote':q,'topic':'material'}]},s,6000)
    e=r['verified_excerpts'][0]
    assert e['start_character']==6008 and e['scientific_status']=='NEEDS_REVIEW'
    assert r['approved_parameter_values']==[]

def test_unknown_execution_fields_rejected():
    with pytest.raises(ValueError):checked_draft({'summary':'x','excerpts':[],'shell':'cmd'},'source',0)
