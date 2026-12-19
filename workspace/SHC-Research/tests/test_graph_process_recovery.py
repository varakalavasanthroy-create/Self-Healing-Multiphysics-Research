"""Actual child-process exit/resume test; inference is clearly labelled synthetic."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import uuid
from shc.architecture_state import BASE,file_sha,sha
from shc.reasoning_graph import verified_payload,ROLES

CHILD=r'''
import json,os,sys
from pathlib import Path
from shc.architecture_state import Registry
from shc.reasoning_graph import run
from shc.local_reasoning import contract
root=Path(sys.argv[1]);mode=sys.argv[2];request=json.loads((root/'request.json').read_text())
reg=Registry(root/'registry.sqlite')
def fake(role,payload,backend):
    with (root/'calls.jsonl').open('a') as f:f.write(json.dumps({'role':role,'simulation':True})+'\n')
    return {'role':role,'status':'PROPOSAL_SCHEMA_VERIFIED','proposal':{'role':role,'decision':'REQUIRES_REVIEW','evidence_ids':[payload['evidence'][0]['evidence_id']],'gaps':['CONTROLLED process recovery fixture, not real inference'],'proposed_next_role':contract().next_role(role)}}
if mode=='resume':
    ident=reg.decision(request['request_id'],request['input_sha'],'APPROVE_VERIFICATION_ONLY','CONTROLLED_TEST_OPERATOR','Controlled process recovery approval, no solver')
else:ident=None
result=run(request,ident,reviewer=fake,registry=reg,checkpoint=root/'checkpoint.sqlite')
(root/(mode+'.json')).write_text(json.dumps(result))
if mode=='crash':os._exit(23)
'''

class ProcessRecovery(unittest.TestCase):
    def test_process_ends_after_checkpoint_and_new_process_resumes_without_role_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);rows,bundle=verified_payload();body={'request_id':str(uuid.uuid4()),'problem':'Controlled checkpoint recovery, no numerical solver or real model calls.',
                'evidence':rows,'bundle_sha256':bundle,'specification_sha256':file_sha(BASE/'ELASTIC_PROOF_SPECIFICATION.md'),'numeric_manifest_sha256':sha({'controlled':True}),'backend':'qualified_local'}
            (root/'request.json').write_text(json.dumps({**body,'input_sha':sha(body)}));child=root/'child.py';child.write_text(CHILD)
            env=os.environ.copy();env['PYTHONPATH']=str(BASE.parents[2]);env['LANGSMITH_TRACING']='false';env['LANGCHAIN_TRACING_V2']='false'
            first=subprocess.run([sys.executable,str(child),str(root),'crash'],env=env,capture_output=True,timeout=45)
            self.assertEqual(first.returncode,23,first.stderr.decode(errors='replace'))
            second=subprocess.run([sys.executable,str(child),str(root),'resume'],env=env,capture_output=True,timeout=45)
            self.assertEqual(second.returncode,0,second.stderr.decode(errors='replace'))
            calls=[json.loads(x)['role'] for x in (root/'calls.jsonl').read_text().splitlines()]
            self.assertEqual(calls,list(ROLES));self.assertTrue(json.loads((root/'resume.json').read_text())['intent']['allowed'])

if __name__=='__main__':unittest.main()
