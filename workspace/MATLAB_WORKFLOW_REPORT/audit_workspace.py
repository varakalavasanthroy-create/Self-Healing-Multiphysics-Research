"""Read-only workspace audit. Output contains paths, numeric profiles and source metadata."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import math
import os
import re
import zipfile
import json

OUT = Path(__file__).resolve().parent / 'engineering_audit'
ROOT = OUT.parents[1]
OUT.mkdir(exist_ok=True)
ARCHIVE = ROOT / 'claude_code project (1).zip'
VISUAL = {'.png','.svg','.jpg','.jpeg','.tif','.tiff','.bmp','.gif','.webp','.fig','.eps','.mp4','.avi','.webm','.drawio','.mmd','.dot'}
TABLE = {'.csv','.tsv'}
SCRIPT = {'.m','.py','.ps1','.jou','.c','.inp','.mac','.js','.mjs','.bat','.sh'}
CONFIG = {'.toml','.ini','.yaml','.yml','.json','.xml','.prj','.wbpj','.slx','.mlx'}
SKIP = {'.git','.venv','node_modules','__pycache__','renderer','lo-profile','private','dependencies-before-security','vendor','.next'}

def writer(stack, name, fields):
    w = csv.writer(stack.enter_context((OUT/name).open('w',encoding='utf-8-sig',newline='')))
    w.writerow(fields)
    return w

def classify(ext, path):
    if ext in VISUAL:
        return 'visual or animation'
    if ext in TABLE:
        return 'delimited table'
    if ext in SCRIPT:
        return 'source or solver command'
    if ext in CONFIG:
        return 'structured configuration or dataset'
    if ext in {'.log','.trn','.out'}:
        return 'execution log'
    if ext in {'.xlsx','.mat','.h5','.rst','.rth','.cdb','.msh','.wbpz'}:
        return 'binary or native solver data'
    if ext in {'.md','.txt','.pdf','.docx','.pptx'}:
        return 'documentation'
    return 'other'

def summarize_table(path, rel, results):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader = csv.reader(f, delimiter='\t' if path.suffix.lower()=='.tsv' else ',')
        header = next(reader, [])
        stats = [[0,math.inf,-math.inf] for _ in header]
        rows = malformed = 0
        for row in reader:
            rows += 1
            malformed += len(row)!=len(header)
            for i,value in enumerate(row[:len(header)]):
                try:
                    val = float(value)
                except ValueError:
                    continue
                if math.isfinite(val):
                    col=stats[i]
                    col[0]+=1
                    col[1]=min(col[1],val)
                    col[2]=max(col[2],val)
        for name,(count,minimum,maximum) in zip(header,stats):
            if count:
                results.writerow([rel,name,rows,count,minimum,maximum,malformed])
        return rows

def run():
    from contextlib import ExitStack
    counts=Counter()
    first_visual={}
    table_cache={}
    selected={}
    with ExitStack() as s:
        files=writer(s,'WORKSPACE_FILE_MAP.csv',['origin','path','bytes','category','analysis_status'])
        visual=writer(s,'VISUAL_ASSET_INDEX.csv',['path','extension','bytes','same_bytes_as','review_status'])
        numbers=writer(s,'NUMERICAL_TABLE_INDEX.csv',['path','column_header','rows','finite_numeric_cells','minimum','maximum','width_mismatch_rows'])
        code=writer(s,'MATLAB_FUNCTION_INDEX.csv',['path','line','function_declaration'])
        paths=writer(s,'ABSOLUTE_PATH_REVIEW.csv',['path','line','finding'])
        errors=writer(s,'SCAN_EXCEPTIONS.csv',['path','reason'])
        for base,dirs,names in os.walk(ROOT):
            dirs[:] = sorted(d for d in dirs if d not in SKIP and Path(base,d)!=OUT)
            for name in sorted(names):
                p=Path(base,name)
                rel=p.relative_to(ROOT).as_posix()
                ext=p.suffix.lower()
                category=classify(ext,rel)
                counts[category]+=1
                status='inventoried'
                try:
                    size=p.stat().st_size
                    if ext in VISUAL:
                        duplicate=''
                        if size<=32_000_000:
                            digest=hashlib.sha256(p.read_bytes()).hexdigest()
                            duplicate=first_visual.setdefault(digest,rel)
                            if duplicate==rel:
                                duplicate=''
                        visual.writerow([rel,ext,size,duplicate,'indexed; see report and figure guide for interpreted subset'])
                    if ext in TABLE and size<=15_000_000:
                        digest=hashlib.sha256(p.read_bytes()).hexdigest()
                        if digest in table_cache:
                            status='same table bytes as '+table_cache[digest]
                        else:
                            rows=summarize_table(p,rel,numbers)
                            status=f'profiled {rows} data rows'
                            table_cache[digest]=rel
                    if ext in SCRIPT and size<=1_000_000:
                        for n,line in enumerate(p.read_text(encoding='utf-8-sig',errors='replace').splitlines(),1):
                            if ext=='.m' and re.match(r'^\s*function\s+',line):
                                code.writerow([rel,n,line.strip().split('%',1)[0]])
                            if re.search(r'''(?i)\b[A-Z]:[\\/](?:Users|Program Files|SHC[-_])''',line):
                                paths.writerow([rel,n,'Drive-qualified environment path. Inspect before moving this workflow.'])
                    if name in {'CLAUDE.md','AGENTS.md','settings.json','settings.local.json','PROJECT_MASTER_ROADMAP.md','PROJECT_POSITION_TRACKER.md'}:
                        selected[rel]=size
                except (OSError,UnicodeError,csv.Error) as e:
                    status='partial read'
                    errors.writerow([rel,type(e).__name__])
                    size=''
                files.writerow(['local',rel,size,category,status])
        with zipfile.ZipFile(ARCHIVE) as z:
            for item in z.infolist():
                if item.is_dir():
                    continue
                rel=item.filename
                ext=Path(rel).suffix.lower()
                category='Git metadata' if '/.git/' in rel else classify(ext,rel)
                counts['ZIP '+category]+=1
                files.writerow(['Claude archive',rel,item.file_size,category,'member indexed'])
                if ext in VISUAL and category!='Git metadata':
                    visual.writerow(['Claude ZIP!'+rel,ext,item.file_size,'','archive asset indexed'])
    (OUT/'SCAN_SUMMARY.json').write_text(json.dumps({'counts':counts,'named_instruction_and_governance_files':selected,'excluded_dependency_and_metadata_dir_names':sorted(SKIP),'unique_profiled_tables':len(table_cache),'hashed_unique_local_visuals':len(first_visual)},indent=2))
    print(json.dumps({'counts':counts,'unique_tables':len(table_cache),'unique_visuals':len(first_visual)}))

if __name__=='__main__':
    run()
