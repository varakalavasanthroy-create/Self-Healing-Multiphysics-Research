"""Actual local PDF/contour/graph ingestion; no Telegram delivery claim."""
import json
from pathlib import Path
import sys
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.reference_ingest import ReferenceStore
from shc.desktop_health import BASE,utc

def main():
    case=BASE/'private/tests'/('attachments-'+uuid4().hex);case.mkdir(parents=True)
    store=ReferenceStore(case/'references.sqlite',case/'files')
    fixtures=[('PDF','reference.pdf',ROOT/'research/evidence_workflow/v20261108_01/sources/stajcic2025.pdf'),
        ('stress contour screenshot','stress_contour.png',ROOT/'research/validation_images/v20261106_01/images/ansys_v2_capsule_total_principal_stress.png'),
        ('scientific graph','graph.png',ROOT/'research/evidence_workflow/v20261108_01/figures/analytical_ansys_convergence.png')]
    results=[]
    for label,name,path in fixtures:
        data=path.read_bytes();result=store.receive(name,data,'CONTROLLED_TEST','fixture:'+str(uuid4()))
        results.append({'fixture':label,'source':str(path),'bytes':len(data),'reference_id':result['reference_id'],
            'sha256':result['sha256'],'status':result['status'],'metadata':result['metadata']})
    try:store.receive('invalid.png',b'MZ not an image','CONTROLLED_TEST','fixture:invalid-file')
    except ValueError:results.append({'fixture':'invalid executable disguised as image','rejected':True})
    else:raise AssertionError('Unsafe file was accepted')
    report={'execution_id':case.name,'observed_at':utc(),'scope':'Actual private local ingestion, not live Telegram reception or general semantic vision qualification',
        'results':results,'passed':all(r.get('status')=='STORED_AND_CONTENT_VERIFIED' or r.get('rejected') is True for r in results)}
    (BASE/'ATTACHMENT_ACCEPTANCE.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

if __name__=='__main__':main()
