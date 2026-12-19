from pathlib import Path
from collections import Counter,defaultdict
import csv,json,os,re,zipfile

O=Path(__file__).resolve().parent
R=O.parent
Z=R/'claude_code project (1).zip'
SKIP={'.git','node_modules','vendor','.next','.cache','private','__pycache__','renderer','lo-profile'}
CAD={'.step','.stp','.brep','.xao','.scdoc','.scdocx','.agdb','.iges','.igs','.x_t','.x_b','.sat','.sldprt','.ipt','.stl'}
WB={'.wbpj','.wbpz','.mechdb','.mechdat','.dsdb','.mechpz'}
MAPDL={'.rst','.rth','.cdb','.db','.inp','.mac','.ans','.emat','.esav','.full'}
FLUENT={'.cas.h5','.dat.h5','.cas','.msh.h5','.msh','.trn','.jou','.flprj'}
IMG={'.png','.jpg','.jpeg','.tif','.tiff','.svg','.webp','.gif','.bmp','.pdf'}
EXCLUDE=re.compile(r'(?i)matlab|simulink|/analytical-v1/|corrected_model|pde.toolbox|octave|/final_qa/|/layout_review/|/page_review/|/qa/')
SCOPE=re.compile(r'(?i)(ansys|fluent|mapdl|apdl|mechanical|workbench|multiphysics|microcapsule_geometry_library|validation_images|advanced_multiphysics|architecture_f|/research/engineering/|simulation_capsule_healing)')

def suffix(name):
    low=name.lower()
    for ext in ('.cas.h5','.dat.h5','.msh.h5'):
        if low.endswith(ext):
            return ext
    return Path(low).suffix

def categorize(ext,rel):
    if ext in WB:return 'Workbench or Mechanical'
    if ext in CAD:return 'CAD'
    if ext in FLUENT:return 'Fluent or mesh artifact'
    if ext in MAPDL:
        if ext in {'.inp','.mac','.db'} and not SCOPE.search(rel):return 'Review input/database type'
        return 'APDL or MAPDL'
    if ext in {'.dat','.out','.log','.wbjn','.xml'} and SCOPE.search(rel):return 'Solver input/output or project record'
    if ext in {'.json','.csv','.txt','.py','.md'} and SCOPE.search(rel):return 'Related configuration, script or reduction'
    return ''

def image_scope(path,ext):
    s=path.lower()
    if EXCLUDE.search(s):
        return 'Excluded analytical tool or report render'
    if s.endswith('.pdf') and not re.search(r'/(?:figures|screenshots|previews|graphics|plots)/',s):
        return 'PDF document indexed, not a saved standalone figure'
    if '/research_figures/' in s:
        return 'Included' if re.search(r'/(p04_native|p05_native|p06_native|p07_inventory|p08_cfd|s0[237]_)',s) else 'Excluded mixed-source publication figure'
    if '/visualizations/' in s or re.search(r'(analytical_ansys_convergence|actual_fluent_comparison|s12_k_and_j_comparison|f06_f07_f10_front_and_filling|b01_spherical_shell_math_verification)',s):
        return 'Excluded cross-tool or unconfirmed mixed-source figure'
    if ('/imports/' in s or s.startswith('claude_code project/')) and not re.search(r'ansys|fluent|mapdl|apdl|workbench',Path(s).name):
        return 'Excluded archive illustration without standalone ANSYS provenance'
    if re.search(r'/(?:src|docs)/|template|worksheet|workbook|contact_sheet',s) and not re.search(r'screenshot|capture|_gui_',s):
        return 'Excluded documentation or workbook image'
    if SCOPE.search(s) or '/captures/' in s:
        return 'Included'
    return 'Outside ANSYS result scope'

def case_bucket(rel,ext,category):
    if ext in WB:
        p=Path(rel)
        if ext in {'.wbpj','.wbpz'}:
            return p.parent.as_posix()+'/'+p.stem
        return p.parent.as_posix()
    return Path(rel).parent.as_posix()

counts=Counter()
cases=defaultdict(lambda:{'types':Counter(),'paths':[]})
bundles=[]
commands=[]
images=[]
files=[]
archives=[]
for root,dirs,names in os.walk(R,followlinks=False):
    folder=Path(root)
    if folder==O:
        dirs[:]=[]
        continue
    dirs[:]=[x for x in dirs if x not in SKIP and not x.startswith('.venv')]
    for name in names:
        path=folder/name
        rel=path.relative_to(R).as_posix()
        counts['files_seen']+=1
        ext=suffix(name)
        if ext in IMG:
            images.append(('Local',rel,ext,image_scope(rel,ext)))
        category=categorize(ext,rel)
        if not category or EXCLUDE.search(rel):
            continue
        if category.startswith('Related') and not re.search(r'(?i)execution|status|manifest|setup|solution|boundary|mesh|material|geometry|report|readme|benchmark|history|admission|balance|validation|registry|gates|force',name):
            continue
        try:
            size=path.stat().st_size
        except OSError:
            counts['stat_failed']+=1
            continue
        files.append(('Local',rel,ext,category,size))
        if ext in WB|FLUENT|CAD|MAPDL and category!='Review input/database type':
            key=case_bucket(rel,ext,category)
            cases[key]['types'][ext]+=1
            cases[key]['paths'].append(rel)
        if ext=='.wbpj':
            store=path.parent/(path.stem+'_files')
            bundles.append([rel,store.relative_to(R).as_posix(),store.is_dir()])
        if ext in {'.inp','.mac','.wbjn','.jou'} and size<=2_500_000 and 'restore-' not in rel and not re.search(r'(?i)/clean_|/baseline/',rel):
            try:
                for j,line in enumerate(path.read_text(encoding='utf-8',errors='replace').splitlines(),1):
                    if re.match(r'(?i)^\s*(ET,|KEYOPT,|MP,|TB,|TBDATA,|NROPT,|CNVTOL,|NLDIAG,|NSUBST,|ANTYPE,|CINT,|^/SOLU)',line):
                        if not EXCLUDE.search(line):
                            commands.append((rel,j,line.strip()))
            except OSError:
                pass
with zipfile.ZipFile(Z) as z:
    for item in z.infolist():
        if item.is_dir():continue
        counts['claude_members']+=1
        rel=item.filename;ext=suffix(rel)
        if '/.git/' in rel:continue
        if ext in IMG:
            images.append(('Claude ZIP',rel,ext,image_scope(rel,ext)))
        category=categorize(ext,rel)
        if category and not EXCLUDE.search(rel):
            files.append(('Claude ZIP',rel,ext,category,item.file_size))
            if ext in WB|FLUENT|CAD|MAPDL and category!='Review input/database type':
                key='Claude ZIP!'+case_bucket(rel,ext,category)
                cases[key]['types'][ext]+=1
                cases[key]['paths'].append(rel)
verified_mechanical=set()
verified_by_case=Counter()
qa_file=O/'MECHANICAL_CAPTURE_QA.csv'
if qa_file.is_file():
    with qa_file.open(encoding='utf-8-sig',newline='') as handle:
        for r in csv.DictReader(handle):
            if r['quality_pass']=='True':
                verified_mechanical.add(r['path'].replace('\\','/'))
                verified_by_case[r['case_id']]+=1
for path in sorted((O/'captures').rglob('*')):
    if path.is_file() and suffix(path.name) in IMG:
        rel=path.relative_to(R).as_posix()
        if '/MECHANICAL/' in rel and rel not in verified_mechanical:
            images.append(('New native export',rel,suffix(path.name),'Excluded Mechanical image without passing review'))
        else:
            images.append(('New native export',rel,suffix(path.name),'Included'))

def write(name,header,rows):
    with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
write('FILE_MANIFEST.csv',['origin','path','type','classification','bytes'],sorted(files))
write('IMAGE_MANIFEST.csv',['origin','path','type','disposition'],sorted(images))
write('WORKBENCH_COMPANION_CHECK.csv',['project','expected_files_directory','directory_present'],sorted(bundles))
write('APDL_SETTINGS_INDEX.csv',['input','line','command'],commands)
write('CASE_MANIFEST.csv',['inventory_id','evidence_group','artifact_counts','evidence_class','example_path','asset_count','verified_new_mechanical_pngs'],
    [(f'A{i:04}',key,' '.join(f'{k}:{v}' for k,v in sorted(c['types'].items())),
        'Native results file present' if any(x in c['types'] for x in ('.rst','.rth','.dat.h5')) else
        'Project or case state present' if any(x in c['types'] for x in WB|{'.cas','.cas.h5','.db'}) else
        'Input, geometry, mesh or transcript only',c['paths'][0],len(c['paths']),verified_by_case[f'A{i:04}'])
     for i,(key,c) in enumerate(sorted(cases.items()),1)])
write('CASE_FILES.csv',['inventory_id','group','native_or_supporting_path'],
      [(f'A{i:04}',key,p) for i,(key,c) in enumerate(sorted(cases.items()),1) for p in c['paths']])
counts.update({'file_manifest_rows':len(files),'case_groups':len(cases),'image_manifest_rows':len(images),'selected_images':sum(x[-1]=='Included' for x in images),'workbench_projects':len(bundles),'apdl_commands':len(commands)})
(O/'AUDIT_COUNTS.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')
print(dict(counts))
