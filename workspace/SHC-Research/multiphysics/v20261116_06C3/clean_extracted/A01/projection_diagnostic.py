"""Independent constrained contact-trace operator from actual exported native mesh.
Reference: affine homogeneous compression, not an assumed target shell property.
No FE solve, material fit, force normalization or threshold alteration.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
import numpy as np
from common import *
from export_native import shape,PTS

def operator(data,return_details=False):
 nodes={n['key']:n for n in data['nodes']};free=[k for k,n in nodes.items() if not n['constrained_gap']];col={k:i for i,k in enumerate(free)}
 rows=len(data['faces'])*4;B=np.zeros((rows,len(free)));weights=[];K=[];p=[];stress=[];gap=[];kin=[]
 for f in data['faces']:
  for j,(a,b) in enumerate(PTS):
   row=len(weights);N=shape(a,b)
   for k,n in zip(f['node_pair_keys'],N):
    if k in col:B[row,col[k]]+=n
   weights.append(f['area_weights_m2'][j]);K.append(f['stiffness_Pa_per_m'][j]);p.append(f['pressure_Pa'][j]);stress.append(np.mean(f['native_solid_face_compression_Pa'][j]));gap.append(f['reconstructed_gap_m'][j]);kin.append(f['penetration_m'][j])
 w=np.array(weights);K=np.array(K);p=np.array(p);stress=np.array(stress);gap=np.array(gap);kin=np.array(kin);scale=np.median(K);kn=K/scale;p0=data['reference_pressure_Pa'];ref=np.full(len(p),p0)
 if any(s not in [2,3] for f in data['faces'] for s in f['status']):raise ValueError('Uniform closed-contact reference is not applicable')
 if (K<=0).any() or (w<=0).any():raise ValueError('Invalid native stiffness/area')
 # M has units m2 after scaling K; f has units N, potential has units Pa.
 M=B.T@((w*kn)[:,None]*B);force_ref=B.T@(w*ref);potential=np.linalg.solve(M,force_ref);pred=kn*(B@potential)
 force_actual=B.T@(w*p);null=ref-pred;delta=np.array([-nodes[k]['normal_gap_m'] for k in free]);from_gap=K*(B@delta)
 sv=np.linalg.svd(np.sqrt(w*kn)[:,None]*B,compute_uv=False);rank=int(np.sum(sv>sv[0]*1e-12));rms=lambda a,b:float(np.sqrt(np.sum(w*(a-b)**2)/np.sum(w*b*b)))
 # Check shared and prescribed boundaries, rather than assuming zero trace.
 constrained=[n for n in nodes.values() if n['constrained_gap']]
 summary=dict(case=data['name'],free_normal_gap_nodes=len(free),Gauss_pressure_samples=len(p),B_rank=rank,Gauss_pressure_force_nullity=len(p)-rank,normal_trace_K_min_Pa_m=float(K.min()),normal_trace_K_max_Pa_m=float(K.max()),K_relative_range=float(np.ptp(K)/np.mean(K)),constrained_nodes=len(constrained),shared_nodes=sum(n['shared_global_node'] for n in constrained),both_prescribed_nodes=sum(n['prescribed_normal_both'] for n in constrained),max_constrained_gap_m=max(abs(n['normal_gap_m']) for n in constrained),native_gap_vs_trace_residual_m=float(np.max(abs(p/K+gap))),max_inferred_multiplier_relative=float(np.max(abs(p-K*kin))/np.max(abs(p))),native_pressure_vs_projection_relative_area_L2=rms(p,pred),native_pressure_vs_affine_reference_relative_area_L2=rms(p,ref),native_solid_traction_vs_affine_reference_relative_area_L2=rms(stress,ref),projection_null_weak_relative=float(np.linalg.norm(B.T@(w*null))/np.linalg.norm(force_ref)),native_free_force_vs_uniform_reference_relative=float(np.linalg.norm(force_actual-force_ref)/np.linalg.norm(force_ref)),native_contact_force_N=float(w@p),affine_reference_contact_force_N=float(w@ref),projected_contact_force_N=float(w@pred),lost_total_force_in_weak_nullspace_N=float(w@null),native_force_bias_to_affine_reference=float((w@p)/(w@ref)-1),native_solid_energy_to_affine_reference=float(data['native_solid_strain_energy_J']/data['reference_strain_energy_J']-1),reduced_trace_mass_condition=float(np.linalg.cond(M)),full_system_condition='NOT_COMPUTED',provenance='DERIVED_OPERATOR_FROM_NATIVE_TOPOLOGY_AND_FIELDS; not a native CINT/contact solver result')
 if return_details:return summary,pred,dict(B=B,w=w,kn=kn,K=K,p=p,stress=stress,M=M,free_force=force_actual)
 return summary,pred

def main():
 out=HERE/'projection_fields';out.mkdir(exist_ok=False);results=[]
 for r in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
  data=load(HERE/r['path']);s,p=operator(data);results.append(s)
  save(out/(data['name']+'.json'),dict(case=data['name'],reference_pressure_Pa=data['reference_pressure_Pa'],predicted_Gauss_pressure_Pa={str(f['element']):p[i*4:(i+1)*4].tolist() for i,f in enumerate(data['faces'])},source_export_sha256=sha(HERE/r['path']),provenance='INDEPENDENT_CONSTRAINED_NORMAL_TRACE_OPERATOR_NOT_NATIVE_SOLVER'))
  print(json.dumps(s),flush=True)
 csvout('CONSTRAINED_TRACE_OPERATOR_DIAGNOSTICS.csv',results);save(HERE/'PROJECTION_DIAGNOSTICS.json',results)
if __name__=='__main__':main()
