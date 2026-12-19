"""Validate offline and live-root replay from a safe clean extraction."""

import json
import shutil
import subprocess
import sys
from zipfile import ZipFile

from common import HERE, ROOT, data, safe, save, write
from verify import archive_contents

archive=HERE/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
items=data(HERE/"DELIVERED_MANIFEST.json")
count=archive_contents(archive,items)
target=HERE/"CLEAN_EXTRACT_01"
target.mkdir(exist_ok=False)
with ZipFile(archive) as z:
    for path in z.namelist():
        dest=safe(target,path)
        dest.parent.mkdir(parents=True,exist_ok=True)
        with z.open(path) as f,dest.open("xb") as o:
            shutil.copyfileobj(f,o)
args=[sys.executable,"-B",str(target/"verify.py")]
attempts=[]
for command in (args,args+["--live-root",str(ROOT)]):
    run=subprocess.run(command,cwd=target,text=True,capture_output=True,timeout=60)
    attempts.append((command,run))
write(HERE/"CLEAN_VERIFICATION.log","\n".join(
    f"{subprocess.list2cmdline(argv)}\nExit code {p.returncode}\n{p.stdout}{p.stderr}" for argv,p in attempts))
if any(p.returncode for _,p in attempts):
    raise SystemExit("Failed clean extraction check. Review CLEAN_VERIFICATION.log.")
result=dict(archive_members=count,offline=json.loads(attempts[0][1].stdout),live=json.loads(attempts[1][1].stdout))
save(HERE/"CLEAN_VERIFICATION.json",result)
print(json.dumps(result,indent=2))
