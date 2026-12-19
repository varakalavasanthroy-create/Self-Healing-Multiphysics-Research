"""Read-only projection of stored source hashes, reviews and actual Prefect state."""
import json
from pathlib import Path
from shc.desktop_health import api
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'research/literature/v20261108_corpus_01'

def read(path,default=None):
    try:return json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError):return default

def snapshot(base=BASE,transport=api):
    inventory=read(base/'INVENTORY_RESULT.json')
    if not inventory:return {'status':'UNVERIFIED','reason':'No executed inventory'}
    qualification=read(base/'local_drafts_v2/QUALIFICATION.json',{})
    collection=read(base/'local_drafts_v2/COLLECTION_STATUS.json',{})
    papers=[read(p,{}) for p in sorted((base/'local_drafts_v2').glob('*/status.json'))]
    papers=[p for p in papers if p]
    run_id=collection.get('prefect_run_id')
    job={'id':run_id,'state':'UNVERIFIED','reason':'No current Prefect observation'}
    if run_id:
        try:
            result=transport('/flow_runs/'+run_id)
            job={'id':run_id,'state':result.get('state',{}).get('type','UNVERIFIED'),'state_name':result.get('state',{}).get('name'),
                 'observed_from':'ACTUAL_PREFECT_API'}
        except Exception:pass
    reacquired=read(base/'REACQUISITION_LOG.json',[])
    extra=read(base.parent/'v20261109_master_01/SOURCE_RECOVERY_RESULT.json',{})
    recovered=extra.get('total_exact_hash_original_pdfs',sum(r.get('status')=='EXECUTED' for r in reacquired))
    matlab=read(base/'MATLAB_EXECUTION.json',{})
    independent=read(base/'INDEPENDENT_CHECKS.json',{})
    capillary=read(base.parent/'v20261109_master_01/CAPILLARY_SMOKE_RESULT.json',{'status':'UNVERIFIED'})
    return {'status':'EXECUTED','collection_id':inventory['execution_id'],
            'indexed_documents':inventory['historical_collection_entries'],'readable_text_derivatives':inventory['readable_text_derivatives'],
            'exact_original_pdf_matches_initial':inventory['original_pdf_exact_hash_matches'],'open_access_pdfs_recovered':recovered,
            'publications_with_publisher_pdf_bytes':extra.get('total_publications_with_pdf_bytes',recovered),
            'full_original_pdf_reviews_completed':0,'draft_papers_recorded':sum(p.get('status')=='NEEDS_REVIEW' for p in papers),
            'draft_chunks_recorded':sum(p.get('chunks_recorded',0) for p in papers),'draft_chunks_failed':sum(p.get('chunks_failed',0) for p in papers),
            'papers':papers,'review_job':job,'local_qualification':qualification.get('status','UNVERIFIED'),
            'matlab':matlab,'independent_checks':{'passed':independent.get('all_passed',False),'count':len(independent.get('checks',[]))},
            'capillary_smoke':capillary,
            'physical_validation':'NOT_ESTABLISHED','approved_material_candidates':0,
            'scope':'Draft text processing is separate from full-paper scientific review and experimental validation.'}
