"""Local mesh/pressure diagnosis and assessment of one controlled new solve."""
import json,csv,re,shutil
import numpy as np
from ansys.mapdl import reader
from common import *
from forensic import sample,norms,read,force_records,PTS,N
def faces_from_native(folder):
 r=reader.read_binary(folder/'crack.rst');ms=read(r,r.nsets-1,'EMS');mn=read(r,r.nsets-1,'EMN');X=dict(zip(r.mesh.nnum,r.mesh.nodes));un,U=r.nodal_solution(r.nsets-1);U=dict(zip(un,U));faces=[];points=[]
 for pair in json.loads((folder/'pairing.json').read_text()):
  e=pair['contact_element'];x=np.array([X[n] for n in pair['lower']]);ud=np.array([U[b]-U[a]+X[b]-X[a] for a,b in zip(pair['lower'],pair['upper'])]);pp=np.asarray(ms[e][:4],float)*1e6;pn=np.asarray(mn[e][8:12],float);kn=np.asarray(mn[e][24:28],float)*1e6
  area=float(np.linalg.norm(np.cross(x[1]-x[0],x[3]-x[0])));faces.append(dict(element=e,xmin=x[:,0].min(),xmax=x[:,0].max(),zmin=x[:,2].min(),zmax=x[:,2].max(),area=area,pressure=pp.tolist()))
  for j,(a,b) in enumerate(PTS):
   coord=N(a,b)@x;gap=float(N(a,b)@ud[:,1]);points.append(dict(element=e,sample=j+1,x_m=coord[0],z_m=coord[2],pressure_Pa=pp[j],native_penetration_m=pn[j],geometric_gap_m=gap,native_stiffness_Pa_per_m=kn[j],pressure_minus_KN_penetration_Pa=pp[j]-kn[j]*pn[j],native_status=int(mn[e][j])))
 return r,faces,points
def main():
 quality=list(csv.DictReader((C/'DEFORMED_MESH_QUALITY.csv').open()));qmap={(a['case'],int(a['element'])):a for a in quality};oldfaces=[];hot=[];correlation=[];damping=[];coordinate_pairs=[]
 for name in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']:
  folder=B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/name;r,faces,points=faces_from_native(folder);oldfaces.append(faces)
  peak=max(points,key=lambda p:p['pressure_Pa']);dz=.002/[4,8,12][len(oldfaces)-1]
  hot.append(dict(case=name,max_native_sample_pressure_Pa=peak['pressure_Pa'],x_m=peak['x_m'],z_m=peak['z_m'],distance_to_end_m=.001-abs(peak['z_m']),distance_to_end_in_axial_cells=(.001-abs(peak['z_m']))/dz,axial_cell_size_m=dz,max_inferred_multiplier_residual_relative=max(abs(p['pressure_minus_KN_penetration_Pa'])/max(p['pressure_Pa'],1) for p in points)))
  for i,time in enumerate(r.time_values):
   mn=read(r,i,'EMN');ids=[p['contact_element'] for p in json.loads((folder/'pairing.json').read_text())];damping.append(dict(case=name,time=float(time),native_SDAMP_max=max(float(abs(mn[e][159:163]).max()) for e in ids),closed_detection_samples=sum(int(np.sum(np.isin(mn[e][:4],[2,3]))) for e in ids),detection_samples=len(ids)*4))
 csvout('NATIVE_PRESSURE_BOUNDARY_LAYER_PROFILE.csv',hot);csvout('NATIVE_STABILIZATION_SAMPLES.csv',damping)
 for name in ['compression_s2_fkn1','compression_s3_fkn1']:
  data=json.loads((C/(name+'_fields.json')).read_text());ref=oldfaces[2 if name.endswith('s2_fkn1') else 1]
  for f in data['faces']:
   pts=[p for p in data['points'] if p['element']==f['element']];other=[]
   for p in pts:
    ff=next(g for g in ref if g['xmin']<=p['reference_x_m']<g['xmax'] and g['zmin']<=p['reference_z_m']<g['zmax'])
    from forensic import tensor_weights
    a=1-2*(p['reference_x_m']-ff['xmin'])/(ff['xmax']-ff['xmin']);b=2*(p['reference_z_m']-ff['zmin'])/(ff['zmax']-ff['zmin'])-1;other.append(float(tensor_weights(a,b)@ff['pressure']))
   error=np.array([p['pressure_Pa'] for p in pts])-other;q=qmap[(name,pts[0]['underlying_solid'])]
   correlation.append(dict(case=name,contact_element=f['element'],underlying_solid=pts[0]['underlying_solid'],center_x_m=.5*(f['xmin']+f['xmax']),center_z_m=.5*(f['zmin']+f['zmax']),local_native_sample_difference_RMS_Pa=float(np.sqrt(np.mean(error**2))),deformed_jac_condition=float(q['deformed_jac_condition']),scaled_jacobian=float(q['deformed_scaled_jac_min']),at_front=f['xmax']>-1e-12,at_outer=f['xmin']<-.001+1e-12,at_end=abs(f['zmin']+.001)<1e-12 or abs(f['zmax']-.001)<1e-12))
 csvout('MESH_QUALITY_AND_PRESSURE_ERROR_CORRELATION.csv',correlation)
 newfolder=HERE/'TARGETED_NATIVE_REFINEMENT/AXIAL_EDGE_COSINE_A01';r,faces,pts=faces_from_native(newfolder);out=[]
 for n in [81,161]:
  for mean in [False,True]:
   _,_,old=sample(oldfaces[2],n,[-.001,0,-.001,.001],mean);_,_,new=sample(faces,n,[-.001,0,-.001,.001],mean)
   out.append(dict(comparison='uniform_fine_vs_axial_edge_cosine',n=n,interpolant='mean' if mean else 'bilinear',**norms(old,new)))
 csvout('TARGETED_REFINEMENT_COMPARISON.csv',out);csvout('TARGETED_NATIVE_POINT_EXPORT.csv',pts)
 csvout('TARGETED_FORCE_RECONCILIATION.csv',force_records(newfolder))
 shutil.copy2(B/'domain_j.py',HERE/'domain_j.py');from domain_j import evaluate
 X=r.mesh.nodes;un,u=r.nodal_solution(r.nsets-1);lookup=dict(zip(un,u));U=np.array([lookup[n] for n in r.mesh.nnum]);nodemap={int(n):i for i,n in enumerate(r.mesh.nnum)};solid=[e for e in r.mesh.elem if e[1]==1];con=np.array([[nodemap[int(n)] for n in e[10:18]] for e in solid]);q=evaluate(X+U,np.zeros_like(X),con,np.ones(len(con),int),np.full(len(con),185),3.4e9,.35,2)
 qual=[dict(element=int(e[8]),det_min_m3=q['det_min'][j],scaled_jac_min=q['scaled_jac_min'][j],max_condition=q['jac_condition'][j],deformed_volume_m3=q['volume'][j]) for j,e in enumerate(solid)];csvout('TARGETED_DEFORMED_QUALITY.csv',qual)
 rf,rn,rd=r.nodal_reaction_forces(r.nsets-1);net=np.array([sum(rf[rd==i]) for i in [1,2,3]])*1e6;err=(newfolder/'crack.err').read_text();log=(newfolder/'solver.out').read_text(errors='replace')
 summary=dict(new_native_solves=1,new_metadata_only_runs=1,native_errors=err.count('*** ERROR ***'),exit_code=json.loads((newfolder/'execution.json').read_text())['exit_code'],max_native_point_penetration_m=max(p['native_penetration_m'] for p in pts),max_projection_gap_residual_m=max(abs(p['native_penetration_m']+p['geometric_gap_m']) for p in pts),max_sample_pressure_Pa=max(p['pressure_Pa'] for p in pts),positive_final_jacobians=bool(q['det_min'].min()>0),min_scaled_final_jacobian=float(q['scaled_jac_min'].min()),max_native_aspect_warning=max(map(float,re.findall('aspect ratio of\\s+([\\d.]+)',err)),default=None),reaction_imbalance=float(np.linalg.norm(net)/sum(abs(rf)*1e6)),stiffness_warning='too big' in err,converged_substeps=len(re.findall('SOLUTION CONVERGED AFTER',log)),final_time=float(r.time_values[-1]),comparisons=out,proof='One axial-mesh diagnostic only, not a new converged series; original failure and thresholds unchanged')
 save(HERE/'TARGETED_ASSESSMENT.json',summary);save(HERE/'TARGETED_FIELD_DATA.json',dict(faces=faces,points=pts))
 print('Boundary profiles',hot);print('Targeted mesh',summary)
if __name__=='__main__':main()
