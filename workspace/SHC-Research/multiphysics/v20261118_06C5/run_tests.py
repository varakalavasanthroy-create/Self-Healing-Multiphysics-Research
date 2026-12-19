"""Write the exact read-only numerical and admission test record."""

import subprocess
import sys

from common import HERE, note

command = [sys.executable, "-B", "-m", "unittest", "-v", "test_stage6c5.py"]
run = subprocess.run(command, cwd=HERE, capture_output=True, text=True)
note(HERE / "TEST_RESULTS.log", "Command " + subprocess.list2cmdline(command) + "\n" +
     run.stdout + run.stderr + f"\nExit code {run.returncode}\n")
print(run.stdout + run.stderr)
raise SystemExit(run.returncode)
