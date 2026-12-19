import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from transition_state import Transitions, classify

class StateTests(unittest.TestCase):
    def test_error_categories_are_distinct(self):
        for failure,want in [({'status':429},'rate_limited_unclassified'),({'status':401},'authentication'),
            ({'status':504},'timeout'),({'code':'insufficient_quota','status':429},'quota_exhausted')]:
            self.assertEqual(classify(failure),want)
    def test_durable_dedup_and_verified_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'state.sqlite'; s=Transitions(path)
            e={'component':'OmniRoute.native.combo','event':'model_result','combo':'TEST',
                'request_id':'one','response_verified':True,'fallback_succeeded':True,
                'selected_model':'local','failure':{'code':'insufficient_quota','status':429},'simulation':True}
            self.assertEqual(s.observe(e)['kind'],'provider_fallback')
            self.assertIsNone(Transitions(path).observe(e))
            e['request_id']='two'; self.assertIsNone(s.observe(e))
            e.update(primary_verified=True,fallback_succeeded=False,response_verified=False)
            self.assertIsNone(s.observe(e))
            e.update(response_verified=True,request_id='three')
            self.assertEqual(s.observe(e)['kind'],'provider_recovery')
            with s.db() as c:self.assertEqual(c.execute('select count(*) from outbox').fetchone()[0],2)
    def test_stream_acceptance_is_not_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Transitions(Path(tmp)/'state.sqlite')
            self.assertIsNone(s.observe({'event':'model_result','fallback_succeeded':True,'response_verified':False}))
    def test_stale_log_replay_cannot_undo_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Transitions(Path(tmp)/'state.sqlite')
            e={'component':'OpenClaw.supported.fallback','event':'model_result','combo':'TEST',
               'timestamp':'2026-11-07T07:00:00+00:00','response_verified':True,'fallback_succeeded':True,'request_id':'a'}
            self.assertIsNotNone(s.observe(e))
            recovery={**e,'timestamp':'2026-11-07T07:02:00+00:00','fallback_succeeded':False,'primary_verified':True,'request_id':'b'}
            self.assertEqual(s.observe(recovery)['kind'],'provider_recovery')
            self.assertIsNone(s.observe({**e,'request_id':'different-export-of-old-event'}))
            self.assertEqual(s.observe({**e,'timestamp':'2026-11-07T07:03:00+00:00','request_id':'c'})['kind'],'provider_fallback')
    def test_same_native_run_id_reexport_is_deduplicated(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Transitions(Path(tmp)/'state.sqlite')
            e={'component':'OpenClaw.supported.fallback','event':'model_result','combo':'TEST','request_id':'same-native-run',
                'timestamp':'2026-11-07T07:00:00+00:00','response_verified':True,'fallback_succeeded':True}
            s.observe(e)
            s.observe({**e,'request_id':'recovery-run','timestamp':'2026-11-07T07:01:00+00:00','fallback_succeeded':False,'primary_verified':True})
            self.assertIsNone(s.observe({**e,'timestamp':'2026-11-07T07:02:00+00:00'}))
    def test_terminal_failure_notifies_once_and_never_claims_fallback_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=Transitions(Path(tmp)/'state.sqlite')
            e={'component':'OpenClaw.supported.fallback','event':'model_failure','terminal':True,'combo':'TEST',
               'request_id':'failed-one','failure':{'status':504},'fallback_succeeded':False}
            alert=s.observe(e);self.assertEqual(alert['kind'],'provider_failure');self.assertFalse(alert['fallback_succeeded'])
            self.assertEqual(alert['failure_category'],'timeout')
            self.assertIsNone(s.observe({**e,'request_id':'failed-two'}))

if __name__=='__main__': unittest.main()
