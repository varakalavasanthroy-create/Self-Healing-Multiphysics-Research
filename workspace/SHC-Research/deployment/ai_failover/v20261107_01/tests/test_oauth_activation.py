"""Controlled guard tests; no credential, network or model request is used."""
import io, json, sys, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import activate_primary
import finish_gmail


class OAuthActivationTests(unittest.TestCase):
    def test_assigned_but_unconsented_gmail_cannot_enable_delivery(self):
        calls=[]
        class LocalFixture:
            def open(self,req,timeout):
                calls.append((req.get_method(),req.full_url))
                if req.full_url.endswith('/login'):d={}
                elif req.full_url.endswith('/workflows/CONTROLLED_WORKFLOW'):
                    d={'nodes':[{'id':'gmail','disabled':True,'credentials':{'gmailOAuth2':{'id':'CONTROLLED_CREDENTIAL'}}}]}
                elif req.full_url.endswith('/credentials/CONTROLLED_CREDENTIAL?includeData=true'):
                    d={'type':'gmailOAuth2','data':{'clientId':'SYNTHETIC_NO_CONSENT'}}
                else:raise AssertionError('Unexpected mutation or network operation')
                return io.BytesIO(json.dumps({'data':d}).encode())
        values={'N8N_OWNER_PASSWORD':'SYNTHETIC_NOT_A_PASSWORD','N8N_TRANSITION_WORKFLOW_ID':'CONTROLLED_WORKFLOW'}
        with patch.object(sys,'argv',['finish_gmail.py','--send-test']), \
             patch.object(finish_gmail,'secrets',return_value=values), \
             patch.object(finish_gmail.urllib.request,'build_opener',return_value=LocalFixture()):
            with self.assertRaisesRegex(SystemExit,'Google consent is not recorded'):
                finish_gmail.main()
        self.assertEqual([method for method,_ in calls],['POST','GET','GET'])

    def test_missing_research_auth_leaves_model_unchanged(self):
        with patch.object(sys,'argv',['activate_primary.py','--model','openai/TEST_ONLY']), \
             patch.object(activate_primary,'cli',return_value=json.dumps({'auth':{'providersWithOAuth':[]}})) as cli:
            with self.assertRaisesRegex(SystemExit,'No OpenClaw OAuth profile'):
                activate_primary.main()
            cli.assert_called_once_with(['models','status','--agent','shc-research','--json'])

    def test_research_auth_reaches_snapshot_before_any_write(self):
        def fixture(args):
            if args==['models','status','--agent','shc-research','--json']:
                return json.dumps({'auth':{'providersWithOAuth':['openai (1)']}})
            if args==['config','get','agents.entries.shc-research.model','--json']:
                raise RuntimeError('CONTROLLED SNAPSHOT BOUNDARY')
            raise AssertionError('Unexpected mutation or request')
        with patch.object(sys,'argv',['activate_primary.py','--model','openai/TEST_ONLY']), \
             patch.object(activate_primary,'cli',side_effect=fixture):
            with self.assertRaisesRegex(RuntimeError,'CONTROLLED SNAPSHOT BOUNDARY'):
                activate_primary.main()

    def test_failed_fallback_publication_restores_previous_route(self):
        before={'primary':'shc-omniroute/shc-local','fallbacks':[]}
        writes=[]
        def fixture(args):
            if args[0:2]==['models','status']:
                return json.dumps({'auth':{'providersWithOAuth':['openai (1)']}})
            if args[0:2]==['config','get']:return json.dumps(before)
            if args[0]=='agent':
                return json.dumps({'status':'ok','result':{
                    'payloads':[{'text':'SHC_PRIMARY_VERIFIED'}],
                    'meta':{'executionTrace':{'fallbackUsed':False,'winnerProvider':'openai'}}}})
            if args[0:2]==['config','set']:
                value=json.loads(args[3]);writes.append(value)
                if value.get('fallbacks'):
                    raise RuntimeError('CONTROLLED PUBLICATION FAILURE')
                return ''
            raise AssertionError('Unexpected command')
        with patch.object(sys,'argv',['activate_primary.py','--model','openai/TEST_ONLY']), \
             patch.object(activate_primary,'cli',side_effect=fixture), \
             patch.object(activate_primary,'save'):
            with self.assertRaisesRegex(RuntimeError,'CONTROLLED PUBLICATION FAILURE'):
                activate_primary.main()
        self.assertEqual(writes[-1],before)
        self.assertEqual(len(writes),3)


if __name__=='__main__':unittest.main()
