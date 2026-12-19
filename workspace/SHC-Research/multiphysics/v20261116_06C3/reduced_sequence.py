"""Independently derived tensor projection and pressure-family diagnostics.
All refinement rows here are reduced mathematical calculations, never FE runs.
"""
import numpy as np
from common import *
from projection_diagnostic import operator
def project1d(edges):
 n=len(edges)-1;h=np.diff(edges);diag=(h[:-1]+h[1:])/3;off=h[1:-1]/6;rhs=(h[:-1]+h[1:])/2
 d=diag.copy();b=rhs.copy()
 for i in range(1,n-1):t=off[i-1]/d[i-1];d[i]-=t*off[i-1];b[i]-=t*b[i-1]
 y=np.zeros(n+1);y[n-1]=b[-1]/d[-1]
 for i in range(n-3,-1,-1):y[i+1]=(b[i]-off[i]*y[i+2])/d[i]
 return y
def qclosed(n):
 r=-2+np.sqrt(3);i=np.arange(n+1);return 1-(r**i+r**(n-i))/(1+r**n)
def exact_pair_sup(n):
 xa=np.linspace(0,1,2*n+1);xb=np.linspace(0,1,4*n+1);za=np.linspace(0,1,n+1);zb=np.linspace(0,1,2*n+1)
 x=np.unique(np.r_[xa,xb]);z=np.unique(np.r_[za,zb]);ax=np.interp(x,xa,qclosed(2*n));bx=np.interp(x,xb,qclosed(4*n));az=np.interp(z,za,qclosed(n));bz=np.interp(z,zb,qclosed(2*n));v=0.
 for i in range(0,len(z),64):v=max(v,float(np.max(abs(az[i:i+64,None]*ax-bz[i:i+64,None]*bx))))
 return v/(bx.max()*bz.max())
def main():
 sequence=[];u=(np.arange(161)+.5)/161
 for n in [4,8,16,32,64,128,256,512,1024]:
  A=np.outer(np.interp(u,np.linspace(0,1,n+1),qclosed(n)),np.interp(u,np.linspace(0,1,2*n+1),qclosed(2*n)));B=np.outer(np.interp(u,np.linspace(0,1,2*n+1),qclosed(2*n)),np.interp(u,np.linspace(0,1,4*n+1),qclosed(4*n)));diff=A-B
  sequence.append(dict(axial_cells_coarse=n,radial_cells_coarse=2*n,axial_cells_fine=2*n,radial_cells_fine=4*n,exact_whole_patch_mesh_difference_relative_Linf=exact_pair_sup(n),sampled161_relative_L1=float(abs(diff).sum()/abs(B).sum()),sampled161_relative_L2=float(np.sqrt(np.sum(diff*diff)/np.sum(B*B))),sampled161_relative_Linf=float(abs(diff).max()/abs(B).max()),reference_uniform_pressure_essential_Linf_error=1.,sampled161_all_norms_under5percent=bool(abs(diff).sum()/abs(B).sum()<=.05 and np.sqrt(np.sum(diff*diff)/np.sum(B*B))<=.05 and abs(diff).max()/abs(B).max()<=.05),provenance='DERIVED_TENSOR_GALERKIN_PROJECTION_ONLY_NO_NATIVE_SOLVE',source='MATH_DERIVATION.md equations1D_mass_projection_and_closed_form'))
 csvout('REDUCED_PROJECTION_REFINEMENT.csv',sequence)
 summaries=[];families=[]
 for r in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
  data=load(HERE/r['path']);s,pred,d=operator(data,True);B=d['B'];w=d['w'];kn=d['kn'];p=d['p'];stress=d['stress'];M=d['M']
  xe=np.unique([x['x_m'] for x in data['nodes']]);ze=np.unique([x['z_m'] for x in data['nodes']]);qx=project1d(xe);qz=project1d(ze);points=np.array([x for f in data['faces'] for x in f['Gauss_coordinates_m']]);tensor=data['reference_pressure_Pa']*np.interp(points[:,0],xe,qx)*np.interp(points[:,2],ze,qz)
  recovered=stress+kn*(B@np.linalg.solve(M,d['free_force']-B.T@(w*stress)))
  rec_force=float(w@recovered);p0=data['reference_pressure_Pa'];rms=float(np.sqrt(np.sum(w*(recovered-p0)**2)/np.sum(w*p0*p0)))
  summaries.append(dict(case=data['name'],tensor_vs_native_operator_relative_L2=float(np.linalg.norm(pred-tensor)/np.linalg.norm(pred)),stress_anchored_free_DOF_force_residual_relative=float(np.linalg.norm(B.T@(w*(recovered-p)))/np.linalg.norm(d['free_force'])),original_native_pressure_integral_N=float(w@p),conditional_stress_anchored_pressure_integral_N=rec_force,one_sided_integral_changed_N=float(w@(recovered-p)),conditional_stress_anchored_reference_relative_L2=rms,conservative_native_pressure_transfer=False,may_replace_frozen_observable=False,provenance='DERIVED_NONUNIQUE_PRESSURE_FAMILY_ANCHORED_TO_NATIVE_SOLID_STRESS; NOT_APPROVED_POSTPROCESSING_CORRECTION'))
  families.append(dict(case=data['name'],pressure_Gauss_Pa=recovered.tolist(),native_pressure_Gauss_Pa=p.tolist(),same_free_DOF_contact_force=True,changed_constrained_reaction_allocation=True,source_export=r['path'],raw_fields_overwritten=False))
 csvout('PRESSURE_NULLSPACE_FAMILY_DIAGNOSTICS.csv',summaries);save(HERE/'CONDITIONAL_PRESSURE_FAMILIES.json',families)
 print('Reduced sequence',sequence[-3:]);print('Tensor/operator and nonunique pressure family',summaries)
if __name__=='__main__':main()
