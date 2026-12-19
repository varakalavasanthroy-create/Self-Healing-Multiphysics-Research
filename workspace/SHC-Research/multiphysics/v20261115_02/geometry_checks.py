"""Analytic intersection checks where exact; unsupported shape stays explicit."""
import json,csv,hashlib
import numpy as np
from campaign import HERE,ROOT,save
def intersect(a,b,center,axes):
 a=(np.asarray(a)-center)/axes;v=(np.asarray(b)-center)/axes
 d=v-a;A=d@d;B=2*a@d;C=a@a-1
 if A<=0:raise ValueError('Zero-length segment')
 disc=B*B-4*A*C
 if disc<0:return []
 return sorted(float(x) for x in [(-B-np.sqrt(disc))/(2*A),(-B+np.sqrt(disc))/(2*A)] if 0<=x<=1)
def main():
 rows=[];base=ROOT/'multiphysics/v20261115_01/project/01_case_registry/cases'
 for f in sorted(base.glob('*.json')):
  c=json.loads(f.read_text());g=c['capsule'];path=c['crack'];legacy=json.loads((ROOT/'microcapsule_geometry_library/cad/v6'/g['id']/'crack_paths.json').read_text());L=path['depth_m'];r=g['diameter_um']*1e-6/2
  centers=np.array([[0,0,0]] if len(g['shapes'])==1 else [[-.22*L,-.16*L,0],[.22*L,-.16*L,0],[0,.24*L,0]])
  if 'centers_fraction' in g:centers=np.array(g['centers_fraction'])*L
  points=np.c_[np.array(path['main']),np.zeros(len(path['main']))];tip=legacy['intended_structural_tip_x_mm']*1e-3
  hits=[]
  for shape,center in zip(g['shapes'],centers):
   if shape=='irregular':hits.append('UNSUPPORTED_ANALYTIC_IRREGULAR');continue
   axes={'sphere':[r,r,r],'prolate':[r/np.sqrt(1.3),r/np.sqrt(1.3),1.3*r],'oblate':[1.2*r,1.2*r,r/1.44]}[shape]
   capsule_hits=[]
   for a,b in zip(points,points[1:]):
    if a[0]>=tip:continue
    if b[0]>tip:b=a+(b-a)*(tip-a[0])/(b[0]-a[0])
    capsule_hits.extend(intersect(a,b,center,np.array(axes)))
   hits.append(len(capsule_hits))
  branch_before_tip=any(any(p[0]<=tip for p in branch) for branch in path['branches'])
  rows.append({'case_id':c['case_id'],'legacy_tip_m':tip,'capsule_surface_crossings_active_centerline':str(hits),'active_branch_before_tip':branch_before_tip,'crack_path_interpolation':path['interpolation'],'status':'BLOCKED_IRREGULAR_POINT_IN_SOLID_REQUIRED' if 'irregular' in g['shapes'] else 'CENTERLINE_INTERSECTION_CHECK_EXECUTED_NOT_3D_SURFACE_PROOF','branch_gate':'NO_ACTIVE_BRANCH_AT_PRESERVED_TIP' if path['branches'] and not branch_before_tip else 'NOT_EXCLUDED','seed':path['seed'],'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
 with (HERE/'GEOMETRY_CHECKS_240.csv').open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 # Independent known geometric intersections and scale reconciliation.
 assert np.allclose(intersect([-2,0,0],[2,0,0],np.zeros(3),np.ones(3)),[.25,.75])
 assert intersect([-2,2,0],[2,2,0],np.zeros(3),np.ones(3))==[]
 save(HERE/'GEOMETRY_TESTS.json',{'tests_passed':2,'records':len(rows),'G01_diameter_m':180e-6,'earlier_40_28um_or_47_50um_fixture':'SEPARATE; not scaled silently into G01','limitations':'Centreline is not full3D crack surface; outer ellipsoid axes exact but normal shell thickness not constant; prescribed crack-tip projection is screening only; unknown rotations would need extension'})
if __name__=='__main__':main()
