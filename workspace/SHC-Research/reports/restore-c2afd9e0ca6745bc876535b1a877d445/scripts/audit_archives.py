"""Inspect local ZIPs without extracting or running downloaded code."""
import csv, hashlib, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent
ESSENTIAL = {'pymapdl', 'pydpf-core', 'pymechanical', 'matlab-mcp-server', 'prefect'}
RECOMMENDED = {'pymechanical-mcp', 'pyworkbench', 'SALib', 'pyvista', 'matlab-agentic-toolkit'}

def main():
    rows=[]
    for path in sorted(SOURCE.rglob('*.zip')):
        if ROOT in path.parents:
            continue
        name=path.stem.removesuffix('-main').removesuffix('-master')
        row={'repository':str(path.relative_to(SOURCE)), 'found':True,
             'sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),
             'version_commit':'Unverified source snapshot', 'category':'Optional — useful later',
             'required':False, 'compatibility':'Backend/runtime verification required',
             'license':'Not established', 'risk':'Unverified provenance; never executed',
             'action':'Retain compressed; review before installation'}
        if name in ESSENTIAL:
            row.update(category='Essential — install/configure',required=True)
        elif name in RECOMMENDED:
            row['category']='Recommended — install after core testing'
        elif any(s in name for s in ('skills','SKILL','workflows','llama.cpp','OpenAlex')):
            row['category']='Reference/example only'
        elif name=='ansys-workbench-mcp':
            row['category']='Requires review or approval'
        try:
            with zipfile.ZipFile(path) as z:
                entries=[e for e in z.infolist() if not e.is_dir()]
                row['files']=len(entries)
                risks=[]; docs={}; scripts=[]
                for e in entries:
                    p=e.filename.replace('\\','/')
                    if p.startswith('/') or re.match(r'^[A-Za-z]:',p) or '..' in p.split('/'):
                        risks.append('Unsafe path: '+p)
                    if (e.external_attr >>16) & 0o170000 == 0o120000:
                        risks.append('Symlink entry: '+p)
                    if e.file_size>100_000_000 or e.file_size/max(1,e.compress_size)>1000:
                        risks.append('Large/high-ratio entry: '+p)
                    if p.endswith(('.ps1','.bat','.sh')) or p.rsplit('/',1)[-1] in ('setup.py','package.json','Makefile'):
                        scripts.append(p)
                    if p.count('/')==1 and re.match(r'(readme|license|copying|pyproject.toml|package.json|composer.json|go.mod|cargo.toml)',e.filename.split('/')[-1],re.I) and e.file_size<1_000_000:
                        docs[p]=z.read(e).decode('utf-8','replace')
                text='\n'.join(docs.values())
                row['requirements']=re.findall(r'(?:requires-python\s*=\s*[^\n]+|^go \d[^\n]+|"node"\s*:\s*"[^"]+"|rust-version\s*=\s*[^\n]+)',text,re.M)
                row['declared_urls']=list(dict.fromkeys(re.findall(r'https://github.com/[\w.-]+/[\w.-]+',text)))[:12]
                lic='\n'.join(v for k,v in docs.items() if re.search(r'/(LICENSE|COPYING)',k,re.I))
                for pattern,label in [('MIT License','MIT'),('Apache License','Apache-2.0'),('GNU GENERAL PUBLIC LICENSE','GPL (inspect version)'),('BSD','BSD (inspect variant)'),('Sustainable Use License','Source-available Sustainable Use License')]:
                    if pattern.lower() in lic.lower(): row['license']=label; break
                row['archive_flags']=risks
                row['installer_candidates']=scripts
                row['root_documents']=list(docs)
                row['readable']=True
                row['provenance']='Declared URLs only; origin not cryptographically verified'
        except (OSError,zipfile.BadZipFile) as exc:
            row.update(readable=False,risk=str(exc),category='Incompatible or blocked')
        rows.append(row)
    (ROOT/'docs/archive-audit.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    lines=['# Software audit','','Local ZIP inspection, no repository code executed. SHA-256 identifies these exact files; it does not establish authenticity. Branch snapshots have no verified commit unless independently established. Directory inspection is not CRC certification.','', '| Repository | Found | Version / Commit | Category | Required | Compatibility | License | Risk | Action |','|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| '+' | '.join(str(r[k]).replace('|','/') for k in ['repository','found','version_commit','category','required','compatibility','license','risk','action'])+' |')
    lines+=['','## Hashes, requirements and extraction flags','']
    for r in rows:
        lines += ['### '+r['repository'],'','SHA-256: `'+r['sha256']+'`','', 'Requirements: '+str(r.get('requirements',[])), '', 'Extraction flags: '+str(r.get('archive_flags',[])), '', 'Installer candidates requiring code review: '+str(len(r.get('installer_candidates',[]))), '', 'Origin: '+r.get('provenance','Unknown')+'. Declared URLs: '+', '.join(r.get('declared_urls',[])), '']
    (ROOT/'docs/SOFTWARE_AUDIT.md').write_text('\n'.join(lines),encoding='utf8')
    print(json.dumps({'archives':len(rows),'flagged':sum(bool(r.get('archive_flags')) for r in rows)}))

if __name__=='__main__': main()
