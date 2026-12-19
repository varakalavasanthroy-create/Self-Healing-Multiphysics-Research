"""Read-only verification of the final portable evidence manifest."""
from pathlib import Path
import json
from integrity import sha,safe

def main():
    root=Path(__file__).resolve().parent
    records=json.loads((root/'FINAL_MANIFEST.json').read_text())
    for row in records:
        p=safe(root,row['path'])
        if p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:
            raise ValueError('Evidence mismatch: '+row['path'])
    print(json.dumps({'files_verified':len(records),'status':'PASS',
          'scope':'File integrity only; not fracture or experimental validation'}))
if __name__=='__main__':main()
