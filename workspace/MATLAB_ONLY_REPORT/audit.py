from pathlib import Path
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv, os, re, json, hashlib, zipfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
ARCHIVE = ROOT / 'claude_code project (1).zip'
IMPORT = ROOT / 'SHC-Research/imports/analytical-9e20085dd0f6'
RE = re.compile(r'(?i)(?:^|[/_ .-])(?:fea|cfd|ansys|fluent|mapdl)(?:$|[/_ .-])|transport|capillary|fluid|wett|washburn|hydraulic|pdeindependent|crack.tip.mesh|[Vv][Oo][Ff]|dimensionalGroups|contactAngle|youngLaplace|fracture_mesh|phase6[/\\]')
VIS = {'.png','.svg','.jpg','.jpeg','.pdf','.fig','.tif','.tiff','.gif','.mp4','.avi','.drawio','.mmd'}
DATA = {'.csv','.tsv','.json','.mat','.xlsx','.slx','.log','.txt','.xml','.yaml','.md'}
TOKEN = re.compile(r'(?i)(\bC:[\\/]|\bD:[\\/]|[A-Z]:[\\/]Program Files)')
TEST = re.compile(r'(?i)\b(assert|verify\w+|guardRequire|tolerance\w*|maxiter\w*|\w*tol|rcond|exitflag)\b')
LOCALS = ('SHC-Research/matlab/','SHC-Research/models/analytical-v1/','SHC-Research/imports/analytical-9e20085dd0f6/','SHC-Research/research/phase11/','matlab files/','MATLAB_ONLY_REPORT/')
AUTH = ('SHC-Research/matlab/','SHC-Research/models/analytical-v1/')

def in_scope(path):
    return not RE.search(path) and not any(p in path for p in ('/base64/', '/.git/', '/phase_06/','/phase_12/','case_geometry_results'))

def sha(b):
    return hashlib.sha256(b).hexdigest()

def sheet(stack,name,columns):
    w=csv.writer(stack.enter_context((OUT/name).open('w',encoding='utf-8-sig',newline='')))
    w.writerow(columns)
    return w

def run():
    count=Counter()
    source_hashes={}
    dirs=set()
    key_dirs=Counter()
    names=defaultdict(dict)
    root_exceptions=[]
    with ExitStack() as s:
        files=sheet(s,'PROJECT_TREE.csv',['origin','path','size_bytes','classification'])
        matlab=sheet(s,'MATLAB_SOURCE_INDEX.csv',['origin','path','sha256','line_count','status','first_matching_source','same_name_variants'])
        lines=sheet(s,'MATLAB_IMPLEMENTATION_INDEX.csv',['path','line','kind','code'])
        validations=sheet(s,'MATLAB_VALIDATION_INDEX.csv',['path','line','code'])
        assets=sheet(s,'MATLAB_ASSET_INDEX.csv',['origin','path','bytes','format','interpretation_status'])
        mismatches=sheet(s,'WORKSPACE_AUDIT_FINDINGS.csv',['path','line','finding'])
        comparisons=sheet(s,'CLAUDE_IMPORT_COMPARISON.csv',['member','comparison'])
        numeric=sheet(s,'MATLAB_TABLE_INDEX.csv',['path','column','rows','finite_values','min','max'])

        def register_m(path, data, auth):
            digest=sha(data)
            source=data.decode('utf-8-sig',errors='replace').splitlines()
            first=source_hashes.setdefault(digest,path)
            names[Path(path).name.lower()][digest]=path
            count['parsed_source_m']+=1
            matlab.writerow(['archive' if path.startswith('Claude ZIP!') else 'local',path,digest,len(source),'canonical extraction' if auth else 'source snapshot',first,'see MATLAB_VARIANTS.csv'])
            if auth:
                for num,line in enumerate(source,1):
                    stripped=line.strip()
                    if not stripped or stripped.startswith('%') or RE.search(stripped):
                        continue
                    if TOKEN.search(line):
                        mismatches.writerow([path,num,'Absolute environment path in MATLAB source'])
                    if re.search(r'(?i)(password|api[_-]?key|access[_-]?token|secret)',line):
                        continue
                    kind='signature' if re.match(r'(function|classdef)\b',stripped) else 'executable or declaration'
                    lines.writerow([path,num,kind,stripped])
                    if TEST.search(stripped):
                        validations.writerow([path,num,stripped])

        def table(path,rel):
            with path.open(encoding='utf-8-sig',newline='') as f:
                reader=csv.reader(f)
                labels=next(reader,[])
                profiles=[[0,float('inf'),float('-inf')] for _ in labels]
                n=0
                for row in reader:
                    n+=1
                    for i,value in enumerate(row[:len(labels)]):
                        try:
                            v=float(value)
                        except ValueError:
                            continue
                        if v==v and abs(v)!=float('inf'):
                            p=profiles[i]
                            p[0]+=1
                            p[1]=min(v,p[1])
                            p[2]=max(v,p[2])
                for label,(k,lo,hi) in zip(labels,profiles):
                    if k and not RE.search(label):
                        numeric.writerow([rel,label,n,k,lo,hi])
                count['profiled_csv']+=1

        for folder,sub,files_here in os.walk(ROOT,followlinks=False,onerror=lambda e:root_exceptions.append(str(e))):
            base=Path(folder)
            if base==OUT:
                sub[:]=[]
                continue
            relbase=base.relative_to(ROOT).as_posix()
            dirs.add(relbase)
            infra=any(x in base.parts for x in {'.git','.venv','node_modules','vendor','private','.next','.cache','renderer','lo-profile','dependencies-before-security','__pycache__'})
            for name in files_here:
                p=base/name
                rel=p.relative_to(ROOT).as_posix()
                count['local_files']+=1
                key_dirs[rel.split('/')[0]]+=1
                if infra:
                    count['infrastructure_entries']+=1
                if infra or not in_scope(rel):
                    continue
                ext=p.suffix.lower()
                primary=rel.startswith(LOCALS)
                relevant=primary or ext in {'.m','.mlx','.mat','.slx','.fig'} or 'matlab' in rel.lower() or 'claude' in rel.lower()
                if not relevant:
                    continue
                try:
                    size=p.stat().st_size
                    category='MATLAB source' if ext=='.m' else 'indexed asset' if ext in VIS|DATA else 'related path'
                    files.writerow(['local',rel,size,category])
                    if ext=='.m' and size<=1_000_000:
                        register_m(rel,p.read_bytes(),rel.startswith(AUTH))
                    elif ext in VIS|DATA and primary:
                        assets.writerow(['local',rel,size,ext,'indexed; cited subset interpreted in report'])
                    if ext=='.csv' and size<=2_000_000 and primary and 'regression_snapshot' not in rel and ('/08_uncertainty_' in rel or '/09_optimization_' in rel or '/10_final_' in rel or '/phase11/' in rel or rel.startswith(AUTH)):
                        table(p,rel)
                except (OSError,UnicodeError,csv.Error) as exc:
                    mismatches.writerow([rel,'',type(exc).__name__])
        with zipfile.ZipFile(ARCHIVE) as z:
            for m in z.infolist():
                if m.is_dir():
                    count['archive_directories']+=1
                    continue
                count['archive_files']+=1
                rel=m.filename.split('/',1)[-1]
                if '/.git/' in m.filename or not in_scope(rel):
                    continue
                ext=Path(rel).suffix.lower()
                files.writerow(['Claude ZIP',rel,m.file_size,'archive member'])
                if ext in VIS|DATA:
                    assets.writerow(['Claude ZIP',rel,m.file_size,ext,'indexed legacy asset'])
                local=IMPORT/rel
                status='missing path in imported tree'
                data=None
                if local.is_file() and m.file_size<=16_000_000:
                    data=z.read(m)
                    status='byte identical' if sha(data)==sha(local.read_bytes()) else 'different bytes'
                elif local.is_file():
                    status='comparison deferred for large file'
                comparisons.writerow([rel,status])
                count['claude_'+status]+=1
                if ext=='.m' and m.file_size<=1_000_000:
                    register_m('Claude ZIP!'+rel,data if data is not None else z.read(m),False)
        variants=sheet(s,'MATLAB_VARIANTS.csv',['basename','distinct_file_hashes','sha256','representative_path'])
        for name,versions in sorted(names.items()):
            if len(versions)>1:
                for dig,path in versions.items():
                    variants.writerow([name,len(versions),dig,path])
    count['local_directories']=len(dirs)
    count['unique_matlab_hashes']=len(source_hashes)
    (OUT/'AUDIT_SUMMARY.json').write_text(json.dumps({'counts':count,'top_level_file_counts':key_dirs,'walk_errors':root_exceptions},indent=2),encoding='utf8')
    (OUT/'DIRECTORY_TREE.txt').write_text('\n'.join(sorted(dirs)),encoding='utf-8')
    print(dict(count))

if __name__=='__main__':
    run()
