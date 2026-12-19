"""Portable replay from packaged native-field exports; never starts a solver."""
import argparse,json,csv,uuid
from pathlib import Path
import numpy as np
from common import HERE,save,sha,utc
from domain_j import evaluate,domain,integrate,face_graph
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,default=HERE/'independent_runs/I_L2_A02/fields.npz')
    ap.add_argument('--output',type=Path)
    args=ap.parse_args();src=args.input.resolve();manifest=json.loads((src.parent/'manifest.json').read_text())
    if sha(src)!=manifest['export_sha256']:raise ValueError('Native export checksum mismatch')
    out=args.output or HERE/'replays'/('run_'+uuid.uuid4().hex);out.mkdir(parents=True,exist_ok=False)
    a=np.load(src,allow_pickle=False);fields=evaluate(*[a[k] for k in ['x','u','conn','material','etype','E','nu']],order=4)
    graph=face_graph(a['conn']);rows=[]
    for inner,outer in json.loads((HERE/'criteria.json').read_text())['domains_m']:
        d=domain(a['x'],a['conn'],a['front'],len(a['front'])//2,inner,outer,graph=graph)
        J,c,q,_=integrate(fields,a['conn'],d)
        rows.append(dict(tip_node=int(a['node_ids'][d['tip']]),inner_m=inner,outer_m=outer,J_N_m=J))
    save(out/'result.json',dict(utc=utc(),input_sha256=sha(src),method_sha256=sha(HERE/'domain_j.py'),provenance='DERIVED_FROM_NATIVE_FE_NODAL_INTERPOLANT',results=rows))
    print(json.dumps(dict(output=str(out),results=rows)))
if __name__=='__main__':main()
