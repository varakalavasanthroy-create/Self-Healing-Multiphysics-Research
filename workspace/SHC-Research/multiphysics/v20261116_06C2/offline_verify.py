"""Portable read-only replay. Does not start MAPDL/MATLAB/Fluent or write results."""
import argparse,json,csv,io
from pathlib import Path
from common import sha,safe
from forensic import sample,norms
from scientific_checks import gate

def main():
    p=argparse.ArgumentParser();p.add_argument('--live-root',type=Path);args=p.parse_args();here=Path(__file__).resolve().parent
    mf=here/'DELIVERED_MANIFEST.json';checked=0
    if not mf.exists():raise FileNotFoundError('Missing delivered integrity manifest')
    for row in json.loads(mf.read_text()):
        f=safe(here,row['path'])
        if not f.is_file() or sha(f)!=row['sha256']:raise RuntimeError('Package integrity failure: '+row['path'])
        checked+=1
    src=here/'PACKAGED_SOURCES';faces=[json.loads((src/(n+'_fields.json')).read_text())['faces'] for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']];delta=0;rows=list(csv.DictReader(io.StringIO((src/'SPATIAL_PRESSURE_CONVERGENCE.csv').read_text())))
    for row in rows:
        lim=[-.001,0,-.001,.001] if row['region']=='FULL' else [-.0008,-.0002,-.0005,.0005];n=int(row['n']);i=0 if row['comparison']=='coarse_middle' else 1
        _,_,a=sample(faces[i],n,lim,row['interpolation']=='mean');_,_,b=sample(faces[i+1],n,lim,row['interpolation']=='mean');v=norms(a,b)
        delta=max(delta,max(abs(v[k]-float(row[k])) for k in v))
    if delta>1e-12:raise RuntimeError('Original norm reproduction failed')
    admission=json.loads((here/'STAGE6C2_CONTACT_ADMISSION.json').read_text());decision=gate({x['criterion']:x['outcome'] for x in admission['criteria']})
    if admission['Gate_6A']!=decision or decision!='REJECTED':raise RuntimeError('Unsupported admission promotion')
    live=0
    if args.live_root:
        for row in json.loads((here/'SOURCE_ARTIFACT_MANIFEST.json').read_text()):
            f=safe(args.live_root,row['workspace_relative'])
            if not f.is_file() or sha(f)!=row['sha256']:raise RuntimeError('Live source mismatch: '+str(f))
            live+=1
    print(json.dumps(dict(package_hashes_checked=checked,original_norm_rows=len(rows),max_norm_reproduction_error=delta,live_source_hashes_checked=live,Gate_6A=decision,solver_launched=False)))
if __name__=='__main__':main()
