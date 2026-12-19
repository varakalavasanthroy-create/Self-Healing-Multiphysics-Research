"""Inventory all historical Stage 6 artifacts and pin the admission and audit records."""
import hashlib
import json
from pathlib import Path

stage=Path(__file__).resolve().parent
def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

history=[]
for folder in sorted(stage.parent.glob("v*")):
    if folder == stage or "_06" not in folder.name or not folder.is_dir():
        continue
    records=[]
    for f in sorted(folder.iterdir()):
        if f.is_file() and any(x in f.name for x in ("ADMISSION","AUDIT","FAILURE","GATE","NEXT_EXECUTABLE","CRITERIA")):
            entry={"file":f.name,"sha256":digest(f)}
            if f.suffix==".json" and "ADMISSION" in f.name:
                data=json.loads(f.read_text(encoding="utf-8-sig"))
                entry["decision_summary"]={k:v for k,v in data.items()
                    if any(x in k.lower() for x in ("gate","decision","determination","stage_6d","qualified"))}
            records.append(entry)
    history.append({"stage":folder.name,
                    "inventory":[{"path":p.relative_to(folder).as_posix(),"bytes":p.stat().st_size}
                         for p in sorted(folder.rglob("*")) if p.is_file()],
                    "review_records":records})
with (stage/"STAGE6_HISTORICAL_INVENTORY.json").open("x",encoding="utf-8") as f:
    json.dump(history,f,indent=2)
print([(r["stage"],len(r["inventory"]),len(r["review_records"])) for r in history])
