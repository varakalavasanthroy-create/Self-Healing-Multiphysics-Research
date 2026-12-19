"""Native reduced matrix classification and physically scaled finite spectrum."""
from common import *
import numpy as np,re
from scipy.linalg import eigh
from scipy.sparse import diags
from scipy.sparse.linalg import eigsh
from hb import read,mapping
def model(name):
 base=HERE/'baseline/Stage6C4/NATIVE_CONTACT_ATTEMPTS'/name
 if name!='ORIGINAL_CYLINDER_PURE_LM':return load(base/'model.json')
 raw=(base/'patch.inp').read_text();nodes={int(n):[float(x),float(y),float(z)] for n,x,y,z in re.findall(r'^N,(\d+),([^,\r\n]+),([^,\r\n]+),([^,\r\n]+)',raw,re.M)};bc=[[int(n),['UX','UY','UZ'].index(a),float(v)] for n,a,v in re.findall(r'^D,(\d+),(UX|UY|UZ),([^,\r\n]+)',raw,re.M)];faces=[]
 for f in load(base/'pairing.json'):
  xx=np.array([nodes[a] for a in f['lower']]);area=(np.linalg.norm(np.cross(xx[1]-xx[0],xx[2]-xx[0]))+np.linalg.norm(np.cross(xx[2]-xx[0],xx[3]-xx[0])))/2
  faces.append(dict(nodes=f['lower'],upper=f['upper'],area_m2=float(area)))
 E=3.4e9;nu=.35
 return dict(nodes=nodes,bc=bc,faces=faces,force_N={},material=dict(E_Pa=E,nu=nu),L_m=.001,pressure_reference_Pa=E*(1-nu)/((1+nu)*(1-2*nu))*.001,kind='ORIGINAL_NONZERO_DIRICHLET')
def one(name,batch):
 from ansys.mapdl import reader
 p=HERE/'NATIVE_MATRIX_EXPORTS'/batch;A,rhs,header=read(p/(name+'.hb'));mp=mapping(p/(name+'.mapping'),A.shape[0]);m=model(name);npmax=max(map(int,m['nodes']));phys=[i for i,n,a in mp if n<=npmax];mult=[i for i,n,a in mp if n>npmax];lookup={(n,a):i for i,n,a in mp};bc={(n,a) for n,a,v in m['bc']};expected={(int(n),a) for n in m['nodes'] for a in range(3)}-bc
 if {(mp[i][1],mp[i][2]) for i in phys}!=expected:raise ValueError('Native free physical equation set mismatch')
 source=PRIOR/'NATIVE_CONTACT_ATTEMPTS'/name/'patch.rst';r=reader.read_binary(source);un,u=r.nodal_solution(r.nsets-1);U={int(n):v for n,v in zip(un,u)};x=np.array([U[n][a] for i,n,a in mp]);f=np.array([m['force_N'].get(str(n),0.)/1e6 if a==1 else 0 for i,n,a in mp]);nonzero_D=any(v!=0. for n,a,v in m['bc']);physical_residual=None if nonzero_D else float(np.linalg.norm(A@x-f)/np.linalg.norm(f));rhs_relative=None if nonzero_D else float(np.linalg.norm(rhs-f)/np.linalg.norm(f))
 L=m['L_m'];E=m['material']['E_Pa']/1e6;scale=np.full(A.shape[0],L);details=[];pattern=pressure_check=None
 if mult:
  if any(mp[j][2]!=2 for j in mult):raise ValueError('Unexpected native internal DOF labels')
  # Independent reference nodal basis areas, not native nodal CAREA sums.
  area={};pairs={}
  for face in m['faces']:
   for lo,hi in zip(face['nodes'],face['upper']):area[lo]=area.get(lo,0)+face['area_m2']/4;pairs[lo]=hi
  C=A[phys,:][:,mult].toarray();physical_lookup={i:k for k,i in enumerate(phys)};errors=[];pressure_errors=[]
  for k,j in enumerate(mult):
   col=C[:,k];nonzero=np.flatnonzero(abs(col)>max(abs(col))*1e-10);candidates=[(z,mp[phys[z]][1]) for z in nonzero if mp[phys[z]][2]==1 and mp[phys[z]][1] in area]
   if len(candidates)!=1:raise ValueError('Native multiplier is not a local paired-normal constraint')
   row,lo=candidates[0];hi=pairs[lo];alpha=float(col[row]/area[lo]);pred=np.zeros(len(phys));pred[row]=alpha*area[lo];pred[physical_lookup[lookup[hi,1]]]=-alpha*area[lo];err=float(np.linalg.norm(col-pred)/np.linalg.norm(col));errors.append(err)
   if alpha<=0:raise ValueError('Pressure sign/scale not compatible with declared closure direction')
   scale[j]=E/alpha;pressure_Pa=alpha*x[j]*1e6;pressure_errors.append(abs(pressure_Pa-m['pressure_reference_Pa'])/m['pressure_reference_Pa'])
   details.append(dict(matrix_equation=j+1,internal_node=mp[j][1],stored_DOF='UZ',lower_physical_node=lo,upper_physical_node=hi,reference_basis_area_m2=area[lo],pressure_scale_MN_per_m3=alpha,native_generalized_coordinate=float(x[j]),derived_pressure_Pa=pressure_Pa,coupling_pattern_relative=err))
  pattern=max(errors);pressure_check=max(pressure_errors)
  if pattern>1e-8 or pressure_check>1e-5:raise ValueError('Native pressure coordinate conversion failed its predeclared check')
  if np.max(abs(A[mult,:][:,mult].toarray()))>1e-12:raise ValueError('Nonzero multiplier block requires a different model interpretation')
 scaled=(diags(scale)@A@diags(scale)/(E*L**3)).tocsc()
 if A.shape[0]<=2000:
  dense=scaled.toarray();ev,V=eigh(dense);absval=abs(ev);tol=max(absval)*max(dense.shape)*np.finfo(float).eps*10;idxmin=int(np.argmin(absval));idxmax=int(np.argmax(absval));norm=max(absval);res=max(np.linalg.norm(dense@V[:,i]-ev[i]*V[:,i])/norm for i in [idxmin,idxmax]);nneg=int(sum(ev<-tol));npos=int(sum(ev>tol));zeros=int(sum(absval<=tol));method='DENSE_ALL_SYMMETRIC_EIGENPAIRS'
 else:
  v0=np.linspace(1,2,scaled.shape[0]);v0/=np.linalg.norm(v0)
  if name=='PURE_LM_N12':
   # A documented default-space failure is retained. Separate algebraic
   # extrema avoid magnitude-cluster competition; broader Krylov space,
   # tighter iteration cap and unchanged eigenpair residual acceptance.
   hi,Vhi=eigsh(scaled,k=1,which='LA',v0=v0,ncv=64,tol=1e-10,maxiter=600)
   lo,Vlo=eigsh(scaled,k=1,which='SA',v0=v0,ncv=64,tol=1e-10,maxiter=600)
   big=np.r_[lo,hi];Vbig=np.column_stack([Vlo,Vhi])
  else:big,Vbig=eigsh(scaled,k=2,which='LM',v0=v0,tol=1e-10,maxiter=2000)
  small,Vsmall=eigsh(scaled,k=2,sigma=0,which='LM',v0=v0,tol=1e-10,maxiter=2000)
  absval=np.array([min(abs(small)),max(abs(big))]);norm=max(absval);tol=norm*A.shape[0]*np.finfo(float).eps*10;res=max([np.linalg.norm(scaled@vec-value*vec)/norm for values,vectors in [(big,Vbig),(small,Vsmall)] for value,vec in zip(values,vectors.T)]);nneg=npos=None;zeros=0 if min(abs(small))>tol else None;method='SPARSE_EXTREME_AND_SHIFT_INVERT_NEAREST_ZERO_EIGENPAIRS; full inertia not computed'
 result=dict(name=name,batch=batch,native_reduced_dimension=A.shape[0],physical_free_DOFs=len(phys),native_active_internal_multiplier_DOFs=len(mult),negative_eigenvalues=nneg,positive_eigenvalues=npos,near_zero_eigenvalues=zeros,rank_tolerance=tol,min_abs_dimensionless_eigenvalue=float(min(absval)),max_abs_dimensionless_eigenvalue=float(max(absval)),dimensionless_spectral_condition=float(max(absval)/min(absval)),spectral_method=method,extreme_eigenpair_relative_residual=float(res),native_matrix_times_saved_solution_vs_applied_load_relative=physical_residual,native_saved_RHS_vs_applied_load_relative=rhs_relative,equilibrium_caveat='Nonzero Dirichlet lifting K_fd*u_d not exported: total reduced applied-load residual NOT ASSESSED' if nonzero_D else 'Saved nonlinear RHS is a Newton residual, not the total applied load; total equilibrium checked separately against original nodal loads',contact_coupling_pattern_relative=pattern,native_eta_pressure_reference_relative=pressure_check,pressure_coordinate_conversion='DERIVED_FROM_NATIVE_COUPLINGS_AND_INDEPENDENT_REFERENCE_BASIS_AREAS; checked against separate native pressure reference' if mult else 'NO_MULTIPLIER_ROWS',scale='u=L*u_hat; eta=(E_native/alpha)*p_hat; congruence / (E_native*L^3), native m/MN',scope='ACTUAL_SAVED_REDUCED_NATIVE_TANGENT_ONLY; no unreduced whole-system/general inf-sup claim',HB=header,original_Gate6A='REJECTED',general_inf_sup='NOT_PROVEN',native_source_full_sha256=sha(PRIOR/'NATIVE_CONTACT_ATTEMPTS'/name/'patch.full'),candidate_interface_pairs=len({a for face in m['faces'] for a in face['nodes']}),pairs_with_no_active_native_multiplier=len({a for face in m['faces'] for a in face['nodes']})-len(mult) if mult else None)
 out=HERE/'OPERATOR_RESULTS'/name;out.mkdir(parents=True,exist_ok=False);save(out/'RESULTS.json',result);save(out/'MULTIPLIER_COORDINATES.json',details);save(out/'EQUATION_MAPPING.json',[dict(equation=i+1,node=n,DOF=['UX','UY','UZ'][a],kind='physical_displacement' if i in phys else 'native_internal_generalized_multiplier') for i,n,a in mp]);save(out/'SAVED_SOLUTION_AND_LOADS.json',dict(native_coordinate=x.tolist(),independently_assembled_applied_load_MN=f.tolist(),saved_native_rhs=rhs.tolist(),source_RST_sha256=sha(source)))
 print(json.dumps({k:v for k,v in result.items() if k!='HB'}));return result
def main():
 rows=[one(n,'A01') for n in ['AL_GAUSS','PURE_LM_NODAL']];save(HERE/'COARSE_NATIVE_OPERATOR_RESULTS.json',rows)
if __name__=='__main__':main()
