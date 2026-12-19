import copy, json, sys, unittest
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'scripts'))
from run_research_agent import receipt_event
from openclaw_events import normalized
from transition_state import classify

class NativeEvidenceTests(unittest.TestCase):
    def test_actual_openclaw_tool_receipt(self):
        raw=json.loads((BASE/'reports/openclaw-gateway-agent-test.json').read_text())
        result=json.loads(raw['stdout']);event=receipt_event(result)
        self.assertTrue(event['primary_verified']);self.assertFalse(event['fallback_succeeded'])
        self.assertEqual(result['result']['meta']['toolSummary']['tools'],['read'])
    def test_actual_native_fallback_and_auth_are_not_recovery(self):
        d=json.loads((BASE/'reports/openclaw-native-fallback-test.json').read_text())
        first=receipt_event(json.loads(d['fallback_turn']['stdout']))
        second=receipt_event(json.loads(d['recovery_turn']['stdout']))
        self.assertTrue(first['fallback_succeeded']);self.assertTrue(first['simulation'])
        self.assertFalse(second['primary_verified'])
        self.assertEqual(classify(second['failure']),'authentication')
        self.assertNotEqual(classify(first['failure']),'quota_exhausted') # native code is masked; billing alone is insufficient
    def test_actual_supported_log_success_marker(self):
        events=json.loads((BASE/'reports/openclaw-structured-fallback-events.json').read_text())
        accepted=[normalized(d) for d in events if normalized(d)]
        self.assertEqual(len(accepted),2)
        self.assertTrue(all(d['fallback_succeeded'] and d['simulation'] for d in accepted))
        self.assertTrue(all(normalized(d) is None for d in events if d['fallbackStepFinalOutcome']=='next_fallback'))
    def test_cancelled_receipt_does_not_confirm_recovery(self):
        raw=json.loads((BASE/'reports/openclaw-gateway-agent-test.json').read_text());d=json.loads(raw['stdout'])
        d['result']['meta']['completion']['finishReason']='cancelled'
        self.assertIsNone(receipt_event(d))

if __name__=='__main__':unittest.main()
