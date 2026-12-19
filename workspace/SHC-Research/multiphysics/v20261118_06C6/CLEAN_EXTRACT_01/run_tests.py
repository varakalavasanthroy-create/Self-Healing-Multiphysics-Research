"""Write an immutable exact regression result."""

import subprocess
import sys

from common import HERE, write

args=[sys.executable,"-B","-m","unittest","-v","test_stage6c6.py"]
out=subprocess.run(args,cwd=HERE,capture_output=True,text=True,timeout=60)
record=f"{subprocess.list2cmdline(args)}\n{out.stdout}{out.stderr}\nExit code {out.returncode}\n"
write(HERE/"TEST_RESULTS.log",record)
print(record,flush=True)
raise SystemExit(out.returncode)
