from pathlib import Path
from shutil import copy2,copytree,ignore_patterns
from collections import Counter
import csv,hashlib,io,json
import fitz,numpy as np
from PIL import Image

O=Path(__file__).resolve().parent
R=O.parent
BASE=R/'SHC-Research/multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11'
receipt=json.loads((O/'captures/mechanical_replay_receipt.json').read_text())
for case in receipt['records']:
    assert case['pinned_originals_unchanged'] is True
    source=Path(case['source'])
    copied=Path(case['copy'])
    base=O/'captures/MECHANICAL'/case['case']
    source_tree=source.parents[3]
    assert source_tree.parent.parent==BASE
    for folder in sorted(base.glob('isolated_project_copy*')):
        if folder.is_dir():
            copytree(source_tree,folder/source_tree.name,dirs_exist_ok=True,
                     ignore=ignore_patterns('.mech_lock','*.lock','*.lck'))
    copy2(source,base/(case['case']+'.mechdb'))
    for f in (source,source_tree/'dp0/SYS-1/MECH/file.rst'):
        rel=f.relative_to(source_tree)
        restored=copied.parents[3]/rel
        assert hashlib.sha256(f.read_bytes()).hexdigest()==hashlib.sha256(restored.read_bytes()).hexdigest()

paths={}
with (O/'IMAGE_PAGES.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        if row['path'].startswith('ANSYS_ENGINEERING_REPORT/captures/MECHANICAL/') and row['render_status']=='Included':
            paths[row['path']]=int(row['pdf_first'])
qa_file=O/'MECHANICAL_CAPTURE_QA.csv'
with qa_file.open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
doc=fitz.open(O/'ANSYS_STRUCTURAL_AND_FLOW_ENGINEERING_REPORT.pdf')
for row in rows:
    if row['quality_pass']!='True':continue
    rel=row['path'].replace('\\','/')
    dest=R/rel
    assert rel in paths
    if not dest.exists():
        page=doc[paths[rel]-1]
        image_ids=page.get_images(full=True)
        assert len(image_ids)==1
        data=doc.extract_image(image_ids[0][0])['image']
        with Image.open(io.BytesIO(data)) as im:
            im.save(dest,compress_level=3)
    with Image.open(dest) as im:
        a=np.asarray(im.convert('RGB'),dtype=np.float64)
        h,w=a.shape[:2]
        var=float(np.mean(np.var(a[h//4:3*h//4,w//4:3*w//4],axis=(0,1))))
    assert dest.stat().st_size>30720 and w>=1280 and h>=720 and var>25
    row.update(bytes=str(dest.stat().st_size),width=str(w),height=str(h),central_variance=f'{var:.2f}')
    if 'Restored from the embedded PDF image' not in row['notes']:
        row['notes']+=' Restored from the embedded PDF image after temporary cleanup.'
with qa_file.open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
print('Restored and validated', len(paths),'PNG files. Both source DB/result pairs match the restored copies.')
