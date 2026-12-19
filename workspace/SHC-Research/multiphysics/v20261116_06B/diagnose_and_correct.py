import json,re,shutil,csv
import numpy as np
from ansys.mapdl import reader
from common import *
def main():
 src=OLD/'HOMOGENEOUS_CONTACT_BENCHMARK/compression_s1_fkn1'
 r=reader.read_binary(src/'crack.rst');un,u=r.nodal_solution(r.nsets-1);lookup=dict(zip(un,u));raw=np.loadtxt(src/'displacement.csv',delimiter=',',skiprows=1)
 err=max(np.linalg.norm(lookup[int(row[0])]-row[1:4]) for row in raw)
 save(HERE/'RST_MAPDL_DISPLACEMENT_CHECK.json',dict(result_index=r.nsets-1,time=float(r.time_values[-1]),nodes_compared=len(raw),max_absolute_vector_difference_m=err,source='Native APDL displacement.csv uses SET,LAST; reader now same result'))
 # Independently compute supported solid Jacobians and shape metrics.
 shutil.copy2(ROOT/'multiphysics/v20261116_05/domain_j.py',HERE/'domain_j.py')
 from domain_j import evaluate
 nodes=r.mesh.nnum;x=r.mesh.nodes;look={int(n):i for i,n in enumerate(nodes)};elems=[e for e in r.mesh.elem if e[1]==1];en=np.array([int(e[8]) for e in elems]);conn=np.array([[look[int(n)] for n in e[10:18]] for e in elems]);uu=np.array([lookup[int(n)] for n in nodes]);q=evaluate(x,uu,conn,np.ones(len(conn),int),np.full(len(conn),185),3.4e9,.35,2)
 warnings={int(n):float(a) for n,a in re.findall(r'(?:Wedge|Brick) element\s+(\d+) has an aspect ratio of\s+([\d.]+)',(src/'crack.err').read_text())}
 with (HERE/'NATIVE_MESH_QUALITY.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['eid','centroid_radius_m','volume_m3','min_det_J_m3','max_Jac_condition','native_aspect_warning']);w.writerows(zip(en,np.linalg.norm(x[conn].mean(axis=1)[:,:2],axis=1),q['volume'],q['det_min'],q['jac_condition'],[warnings.get(int(e),'') for e in en]))
 save(HERE/'MESH_QUALITY_SUMMARY.json',dict(native_max_aspect=max(warnings.values()),native_warned_elements=len(warnings),positive_Jacobians=bool(q['det_min'].min()>0),max_Jac_condition=float(q['jac_condition'].max()),improved_mesh='NOT_EXECUTED: first isolate tolerance mechanism on identical mesh; high-aspect accuracy remains separate gate'))
 out=HERE/'CORRECTED_NATIVE_CONTACT_ATTEMPTS/FTOL_absolute_0p5nm_A01';out.mkdir(parents=True,exist_ok=False)
 deck=(src/'crack.inp').read_text();assert 'R,1,,,1,.001' in deck
 deck=deck.replace('R,1,,,1,.001','R,1,,,1,-5e-10',1)
 (out/'crack.inp').write_text(deck);shutil.copy2(src/'pairing.json',out/'pairing.json')
 save(out/'input.json',dict(parent_input_sha256=sha(src/'crack.inp'),deck_sha256=sha(out/'crack.inp'),only_change='FTOLN factor .001 -> absolute -5e-10m; FKN=1,KEYOPT10 default0 unchanged',criteria_sha256=sha(HERE/'criteria.json'),purpose='Controlled enforcement correction, not material calibration; full qualification not inferred'))
 from native_driver import solve
 solve(out);print('Native correction completed; assess all gates before sensitivity')
if __name__=='__main__':main()
