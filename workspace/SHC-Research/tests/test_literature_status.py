import json
from shc.literature_status import snapshot

def test_no_inventory_is_unverified(tmp_path):
    assert snapshot(tmp_path,lambda _:None)['status']=='UNVERIFIED'

def test_process_or_completed_draft_is_not_experimental_validation(tmp_path):
    (tmp_path/'INVENTORY_RESULT.json').write_text(json.dumps({'execution_id':'test','historical_collection_entries':39,
        'readable_text_derivatives':39,'original_pdf_exact_hash_matches':0}))
    d=tmp_path/'local_drafts_v2';d.mkdir();(d/'COLLECTION_STATUS.json').write_text(json.dumps({'prefect_run_id':'test'}))
    (d/'D01').mkdir();(d/'D01/status.json').write_text(json.dumps({'status':'NEEDS_REVIEW','chunks_recorded':7,'chunks_failed':0}))
    r=snapshot(tmp_path,lambda _:{'state':{'type':'COMPLETED','name':'Completed'}})
    assert r['review_job']['state']=='COMPLETED' and r['draft_papers_recorded']==1
    assert r['full_original_pdf_reviews_completed']==0 and r['physical_validation']=='NOT_ESTABLISHED'

def test_api_failure_does_not_infer_running_state(tmp_path):
    (tmp_path/'INVENTORY_RESULT.json').write_text(json.dumps({'execution_id':'test','historical_collection_entries':39,
        'readable_text_derivatives':39,'original_pdf_exact_hash_matches':0}))
    d=tmp_path/'local_drafts_v2';d.mkdir();(d/'COLLECTION_STATUS.json').write_text(json.dumps({'prefect_run_id':'test'}))
    def unavailable(_):raise ConnectionError()
    r=snapshot(tmp_path,unavailable)
    assert r['review_job']['state']=='UNVERIFIED'
