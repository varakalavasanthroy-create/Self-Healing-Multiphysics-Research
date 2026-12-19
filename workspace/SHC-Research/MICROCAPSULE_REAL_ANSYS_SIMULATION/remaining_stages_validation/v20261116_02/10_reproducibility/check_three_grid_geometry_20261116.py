from pathlib import Path
import json,csv,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_02';S=O/'07_numerical_verification/three_grid_native_study'
def count_intersections(tris,axis,fixed,lo,hi):
 other=1-axis;vv=[]
 for t in tris:
  if t[:,other].min()>fixed or t[:,other].max()<fixed:continue
  x=[]
  for a,b in zip(t,np.roll(t,-1,axis=0)):
   if (a[other]-fixed)*(b[other]-fixed)<0:x.append(a[axis]+(b[axis]-a[axis])*(fixed-a[other])/(b[other]-a[other]))
  if len(x)==2:
   a=max(lo,min(x));b=min(hi,max(x))
   if b-a>1e-12:vv.append((a,b))
 return len(vv),sum(b-a for a,b in vv)
rows=[]
for level in [1,2,3]:
 d=S/'07_fluent_meshes'/f'CFD01_L{level}';g=json.loads((d/'geometry.json').read_text());z=np.load(d/'topology.npz');pts=z['points'];t=pts[z['triangles']];a=z['areas'];cent=z['centres'];ri=g['Ri_m'];depth=g['equivalent_depth_m'];core=(cent**2).sum(axis=1)<ri**2;crack=cent[:,0]>=g['Ro_m'];necks,necklen=count_intersections(t,0,.101e-6,ri,g['Ro_m']);across,aperture=count_intersections(t,1,(ri+g['Ro_m'])/2,-g['aperture_m']/2,g['aperture_m']/2)
 assert np.all(a>0);assert abs(necklen-g['t_m'])<1e-12;assert abs(aperture-g['aperture_m'])<1e-12
 rows.append({'level':level,'cells':len(t),'minSICN':g['minSICN'],'area_m2':float(a.sum()),'cad_area_m2':g['CAD_fluid_area_m2'],'relative_area_error':float(a.sum()/g['CAD_fluid_area_m2']-1),'centroid_initial_core_m3':float(a[core].sum()*depth),'sphere_inventory_m3':g['spherical_core_volume_m3'],'centroid_initial_core_relative_error':float(a[core].sum()*depth/g['spherical_core_volume_m3']-1),'centroid_crack_capacity_m3':float(a[crack].sum()*depth),'nominal_crack_capacity_m3':g['aperture_m']*200e-6*depth,'cells_through_1p8um_neck_on_y0p101um':necks,'cells_across_10um_aperture_at_neck_midplane':across,'minimum_edge_m':g['min_edge_m'],'capillary_dt_screen_s':.4*math.sqrt(970*g['min_edge_m']**3/(math.pi*.032))})
with (O/'07_numerical_verification/THREE_GRID_GEOMETRIC_DISCRETIZATION.csv').open('w',newline='')as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
fig,ax=plt.subplots(1,2,figsize=(9,3.8),constrained_layout=True)
ax[0].loglog([r['cells']for r in rows],[abs(r['relative_area_error'])*100 for r in rows],'o-');ax[0].set(xlabel='Actual triangular cells',ylabel='Absolute CAD-area error (%)',title='Geometry discretization only')
ax[1].plot([r['level']for r in rows],[r['centroid_initial_core_relative_error']*100 for r in rows],'o-');ax[1].set(xlabel='Mesh level',ylabel='Initial core inventory error (%)',title='Centroid-based t=0 phase assignment');ax[1].set_xticks([1,2,3]);ax[1].axhline(0,color='black',lw=.8)
for ext in ['png','svg','tiff']:fig.savefig(O/'09_figures_and_reports'/('V05_GEOMETRY_AND_INITIALIZATION_ERRORS.'+ext),dpi=300,bbox_inches='tight')
plt.close(fig)
(O/'07_numerical_verification/GEOMETRIC_CHECKS.json').write_text(json.dumps({'status':'PASSED_GEOMETRY_CHECKS_ONLY','physical_boundary_lengths_verified':True,'positive_cell_areas':True,'rows':rows,'CFD_spatial_convergence':'NOT_ESTABLISHED_BY_GEOMETRY_CHECKS','native_solver_steps':0},indent=2))
print(json.dumps(rows,indent=2))
