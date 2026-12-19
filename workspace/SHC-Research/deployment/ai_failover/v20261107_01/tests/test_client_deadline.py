import json, sys, time, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from run_research_agent import invoke_once
from common import save

class DeadlineTests(unittest.TestCase):
    def test_descendant_pipe_cannot_hold_client_indefinitely(self):
        # Controlled process fixture; no model/provider or engineering operation.
        executable=getattr(sys,'_base_executable',sys.executable)
        code="import subprocess,sys,time; subprocess.Popen([sys.executable,'-c','import time; time.sleep(1)']); time.sleep(10)"
        start=time.monotonic();r=invoke_once([executable,'-c',code],.2);elapsed=time.monotonic()-start
        self.assertEqual(r.returncode,124)
        self.assertEqual(json.loads(r.stdout)['status'],'CLIENT_OUTCOME_UNKNOWN')
        self.assertLess(elapsed,3)
        save('client-timeout-control-test.json',{'test_class':'CONTROLLED LOCAL PROCESS AND DESCENDANT PIPE',
            'elapsed_seconds':elapsed,'exit_code':r.returncode,'outcome':'unknown; not retried','passed':True})

if __name__=='__main__':unittest.main()
