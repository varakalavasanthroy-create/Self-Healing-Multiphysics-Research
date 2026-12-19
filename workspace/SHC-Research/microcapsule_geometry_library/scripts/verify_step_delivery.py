"""Verify original failed CAD hashes and the delivered repair ZIP integrity."""
import hashlib,json,zipfile
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
data=json.loads((BASE/'validation/artifact_manifest.json').read_text());records=data['files'] if isinstance(data,dict) else data
previous={r['path']:r['sha256'] for r in records};checks=[]
for cid in ['G05','G06','G07','G10','G11']:
    for kind in ['Mechanical','Fluent']:
        for ext in ['step','brep']:
            rel=f'cad/v6/{cid}/{cid}_{kind}.{ext}';actual=hashlib.file_digest((BASE/rel).open('rb'),'sha256').hexdigest();checks.append({'path':rel,'unchanged':actual==previous[rel]})
with zipfile.ZipFile(BASE/'step_repaired_cases_20261109.zip') as z:
    bad=z.testzip();safe=all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist());count=len(z.namelist())
result={'original_CAD_files_checked':len(checks),'original_CAD_unchanged':all(x['unchanged'] for x in checks),'ZIP_crc_pass':bad is None,'ZIP_safe_paths':safe,'ZIP_entries':count,'checks':checks}
(BASE/'validation/STEP_REPAIR_DELIVERY_INTEGRITY.json').write_text(json.dumps(result,indent=2))
print({k:v for k,v in result.items() if k!='checks'})
if not result['original_CAD_unchanged'] or bad is not None or not safe:raise SystemExit(1)
