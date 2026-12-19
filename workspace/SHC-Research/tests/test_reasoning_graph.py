"""Checkpoint/approval/failure tests using explicitly synthetic model responses."""
from pathlib import Path
import tempfile
import unittest
import uuid
from shc.architecture_state import Registry,BASE,file_sha,sha
from shc.reasoning_graph import run,verified_payload,ROLES
from shc.local_reasoning import contract


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);root=Path(self.tmp.name)
        self.reg=Registry(root/'registry.sqlite');self.checkpoint=root/'checkpoints.sqlite';self.calls=[]
        rows,bundle=verified_payload()
        body={'request_id':str(uuid.uuid4()),'problem':'Audit the exact conditional PMMA/DCPD evidence and homogeneous elastic verification fixture.',
            'evidence':rows,'bundle_sha256':bundle,'specification_sha256':file_sha(BASE/'ELASTIC_PROOF_SPECIFICATION.md'),
            'numeric_manifest_sha256':sha({'controlled':'not-a-real-solver-request'}),'backend':'qualified_local'}
        self.request={**body,'input_sha':sha(body)}

    def fake(self,role,payload,backend):
        self.calls.append(role)
        return {'role':role,'status':'PROPOSAL_SCHEMA_VERIFIED','backend':'CONTROLLED_TEST_NO_REAL_INFERENCE',
            'proposal':{'role':role,'decision':'REQUIRES_REVIEW','evidence_ids':[payload['evidence'][0]['evidence_id']],
                'gaps':['Synthetic test; no scientific approval or physical evidence'],'proposed_next_role':contract().next_role(role)}}

    def invoke(self,decision=None):return run(self.request,decision,reviewer=self.fake,registry=self.reg,checkpoint=self.checkpoint)

    def test_all_roles_checkpoint_then_authenticated_approval_no_replay(self):
        first=self.invoke();self.assertEqual(first['status'],'BLOCKED');self.assertEqual(self.calls,list(ROLES));self.assertTrue(first['pending_review'])
        self.invoke();self.assertEqual(len(self.calls),7)
        decision=self.reg.decision(self.request['request_id'],self.request['input_sha'],'APPROVE_VERIFICATION_ONLY','CONTROLLED_TEST_OPERATOR','Controlled approval of non-executing verification intent')
        resumed=self.invoke(decision);self.assertTrue(resumed['intent']['allowed']);self.assertFalse(resumed['intent']['submitted_by_graph']);self.assertEqual(len(self.calls),7)

    def test_rejection_never_generates_a_solver_intent(self):
        self.invoke();decision=self.reg.decision(self.request['request_id'],self.request['input_sha'],'REJECT','CONTROLLED_TEST_OPERATOR','Controlled rejection')
        result=self.invoke(decision);self.assertFalse(result['intent']['allowed']);self.assertEqual(result['status'],'DEFERRED')

    def test_local_model_failure_stops_without_retry(self):
        def failed(role,payload,backend):self.calls.append(role);return {'role':role,'status':'LOCAL_PROVIDER_FAILED'}
        result=run(self.request,reviewer=failed,registry=self.reg,checkpoint=self.checkpoint)
        self.assertEqual(result['status'],'BLOCKED');self.assertEqual(self.calls,['discovery']);self.assertFalse(result['intent']['allowed'])

    def test_unknown_previous_model_side_effect_not_replayed(self):
        self.reg.event(self.request['request_id'],'agent.discovery','WORKING',{'activity':'STARTED'})
        result=self.invoke();self.assertEqual(result['status'],'BLOCKED');self.assertEqual(self.calls,[])

    def test_source_or_input_tampering_rejected(self):
        self.request['problem']='Changed unapproved instruction'
        with self.assertRaises(ValueError):self.invoke()


if __name__=='__main__':unittest.main()
