import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import uuid
from shc.architecture_state import Registry
from shc import architecture_api as api
from shc.phone_jobs import PhoneLedger

class APIContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.reg=Registry(Path(self.tmp.name)/'registry.sqlite')

    def test_submission_is_confirmed_once_and_retry_is_not_replayed(self):
        calls=[];job=str(uuid.uuid4());request=str(uuid.uuid4())
        def transport(path,body):calls.append((path,body));return {'id':job}
        with patch.object(api,'Registry',return_value=self.reg):
            first=api.submit_analysis(request,transport=transport);second=api.submit_analysis(request,transport=transport)
        self.assertEqual(first['job_id'],job);self.assertTrue(second['duplicate']);self.assertEqual(len(calls),1)
        self.assertEqual(calls[0][1]['parameters'],{'request_id':request})

    def test_unknown_submission_stops_without_network_replay(self):
        calls=[];request=str(uuid.uuid4())
        def transport(*args):calls.append(args);raise TimeoutError('CONTROLLED network failure')
        with patch.object(api,'Registry',return_value=self.reg):
            with self.assertRaises(RuntimeError):api.submit_analysis(request,transport=transport)
            result=api.submit_analysis(request,transport=transport)
        self.assertEqual(result['state'],'SUBMISSION_UNKNOWN');self.assertEqual(len(calls),1)

    def test_no_paths_commands_sql_or_arbitrary_deployments(self):
        for value in ['../private','SELECT * FROM jobs','powershell.exe']:
            with self.assertRaises(ValueError):api.submit_analysis(value)
        with self.assertRaises(ValueError):api.evidence_search('x'*161)
        result=api.evidence_search('PMMA');self.assertTrue(result['results'])
        self.assertTrue(all(x['source_integrity_verified'] for x in result['results']))

    def test_exact_authorized_telegram_command_uses_fixed_analysis_deployment(self):
        cfg={'authorized_users':['1438344444'],'authorized_chats':['1438344444'],'approved_deployments':{'architecture_analysis':api.ANALYSIS_DEPLOYMENT}}
        ledger=PhoneLedger(Path(self.tmp.name)/'phone.sqlite',cfg)
        event={'schema_version':1,'channel':'telegram','sender_id':'1438344444','chat_id':'1438344444','message_id':'900001','content':'/research analyze'}
        receipt=ledger.receive(event);self.assertEqual(receipt['workflow'],'architecture_analysis')
        calls=[];job=str(uuid.uuid4())
        def transport(path,body):calls.append((path,body));return {'id':job}
        ledger.submit_one(transport);self.assertTrue(ledger.receive(event)['duplicate']);self.assertIsNone(ledger.submit_one(transport))
        self.assertEqual(len(calls),1);self.assertEqual(calls[0][1]['parameters'],{'request_id':receipt['id']})
        event['sender_id']='1111111111'
        with self.assertRaises(PermissionError):ledger.receive(event)

if __name__=='__main__':unittest.main()
