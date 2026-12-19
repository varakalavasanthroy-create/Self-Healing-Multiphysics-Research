"""Read native final-time fields; retain unsmoothed data and full-patch extrema."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2');os.environ.setdefault('OMP_NUM_THREADS','2')
from common import *
import numpy as np, re, argparse
from constraint_analysis import shape2,shape3,G
PTS=[(-G,-G),(G,-G),(G,G),(-G,G)];Q=np.array([shape2(a,b) for a,b in PTS])
def records(r,key,iset):
 ids,v,n=r.element_solution_data(iset,key);return {int(i):(np.asarray(a,dtype=float),b) for i,a,b in zip(ids,v,n) if a is not None}
def corners(raw,k4):
 a=np.asarray(raw,float)
 if a.shape!=(4,) or not np.isfinite(a).all():raise ValueError('Missing/corrupted contact samples')
 return np.linalg.solve(Q,a) if k4==0 else a.copy()
def norms(corner,reference,area):
 # Element-aware integration; extrema of a Q1 bilinear field occur at its corners.
 gp,gw=np.polynomial.legendre.leggauss(8);l1=l2=0.
 for x,wx in zip(gp,gw):
  for y,wy in zip(gp,gw):
   err=(shape2(x,y)@corner-reference)/reference;l1+=area*wx*wy/4*abs(err);l2+=area*wx*wy/4*err**2
 return l1,l2,float(max(abs(corner-reference))/reference)
def gate(m):
 L=load(HERE/'FROZEN_PLAN.json')['patch_limits'];checks={
 'native_converged':m['solver_converged'] and m['exit_code']==0 and m['errors']==0,
 'no_penalty_fallback':not m['penalty_fallback_detected'],
 'pressure_L1':m['pressure_reference_L1']<=L['pressure_L1'],
 'pressure_L2':m['pressure_reference_L2']<=L['pressure_L2'],
 'pressure_Linf':m['pressure_reference_Linf']<=L['pressure_Linf'],
 'force_integral_vs_native':m['pressure_vs_native_force_relative']<=L['force_relative'],
 'reference_force':abs(m['native_contact_force_N']-1)<=L['force_relative'],
 'support_equilibrium':m['support_balance_relative']<=L['support_equilibrium_relative'],
 'deformation_reference':m['reference_displacement_relative']<=L['displacement_relative'],
 'geometric_penetration':m['max_geometric_penetration_m']<=L['penetration_m'],
 'native_penetration':m['max_native_penetration_m']<=L['penetration_m'],
 'mesh_jacobian':m['min_deformed_scaled_Jacobian']>=L['min_scaled_Jacobian'],
 'contact_complementarity':m['max_pressure_gap_work_fraction']<=L['complementarity_work_fraction'],
 'contact_status':m['all_contact_closed'],
 'no_auto_stabilization':m['automatic_stabilization_off'] and m['max_saved_SDAMP']==0,
 'pair_balance':m['pair_action_reaction_relative']<=1e-6,
 }
 return dict(decision='PASS' if all(checks.values()) else 'REJECTED',checks={k:bool(v) for k,v in checks.items()},scope='SEPARATE_PATCH_COARSE_NUMERICAL_SCREENS_ONLY_NOT_GATE6A')
def one(name):
 from ansys.mapdl import reader
 folder=HERE/'NATIVE_CONTACT_ATTEMPTS'/name;m=load(folder/'model.json');ex=load(folder/'execution.json');rst=folder/'patch.rst';digest=sha(rst);r=reader.read_binary(rst);i=r.nsets-1
 if float(r.time_values[i])!=1.:raise ValueError('Final result time is not 1')
 # Verify actual native geometry/material/type/connectivity before using generated metadata.
 allX={int(n):np.array(v,float) for n,v in zip(r.mesh.nnum,r.mesh.nodes)};un,uv=r.nodal_solution(i);allU={int(n):np.array(v[:3],float) for n,v in zip(un,uv)};expected={int(k):np.array(v) for k,v in m['nodes'].items()}
 X={n:v for n,v in allX.items() if n in expected};U={n:v for n,v in allU.items() if n in expected}
 internal=set(allX)-set(expected)
 if (internal and m['k2'] not in [3,4]) or set(X)!=set(expected) or max(np.max(abs(X[n]-expected[n])) for n in X)>1e-15:raise ValueError('Native mesh mismatches input')
 if abs(float(r.materials[1]['EX'])*1e6-m['material']['E_Pa'])>1:raise ValueError('Material mismatch')
 elems={int(e[8]):e for e in r.mesh.elem}
 for e in m['solids']:
  if list(map(int,elems[e['id']][10:18]))!=e['nodes']:raise ValueError('Connectivity mismatch')
 nativebc=r.nodal_boundary_conditions(i);bc={(int(n),int(ax)-1):float(v) for n,ax,v in zip(*nativebc) if int(n) in expected}
 if set(bc)!=set((n,ax) for n,ax,v in m['bc']):raise ValueError('Native BC mismatch')
 if any((a,1) in bc for f in m['faces'] for a in f['nodes']+f['upper']):raise ValueError('Constrained interface-normal DOF in clean patch')
 ms=records(r,'EMS',i);mn=records(r,'EMN',i);enf=records(r,'ENF',i);eng=records(r,'ENG',i);ens=records(r,'ENS',i)
 rv,rn,ra=r.nodal_reaction_forces(i);RF=np.array([sum(float(v)*1e6 for v,ax in zip(rv,ra) if ax==j+1) for j in range(3)])
 p0=m['pressure_reference_Pa'];faces=[];tot1=tot2=totA=0.;maxe=0.;forces=np.zeros(3);targetforces=np.zeros(3);pforce_ref=np.zeros(3);pforce_def=np.zeros(3);gapmax=0.;pene=0.;work=0.;Jmin=1.;maxsd=0.
 for f in m['faces']:
  eid=f['id'];lo=f['nodes'];hi=f['upper'];xx=np.array([X[a] for a in lo]);xd=np.array([X[a]+U[a] for a in lo]);jump=np.array([X[b]+U[b]-X[a]-U[a] for a,b in zip(lo,hi)])
  raw=ms[eid][0][:4]*1e6;pc=corners(raw,m['k4']);nativep=mn[eid][0][8:12];stat=mn[eid][0][:4].astype(int);pene=max(pene,max(np.maximum(nativep,0)));gapmax=max(gapmax,float(max(np.maximum(-jump[:,1],0))))
  A=f['area_m2'];a1,a2,ae=norms(pc,p0,A);tot1+=a1;tot2+=a2;totA+=A;maxe=max(maxe,ae);fr=np.zeros(3);fd=np.zeros(3)
  # Reference small-strain and deformed-area integrations are both retained.
  for a,b in PTS:
   N=shape2(a,b);d=.25*np.array([[-(1-b),-(1-a)],[(1-b),-(1+a)],[(1+b),(1+a)],[-(1+b),(1-a)]])
   jr=xx.T@d;jd=xd.T@d;ar=np.cross(jr[:,0],jr[:,1]);ad=np.cross(jd[:,0],jd[:,1])
   if ar[1]<=0 or ad[1]<=0:raise ValueError('Invalid surface orientation')
   pressure=N@pc;fr-=pressure*ar;fd-=pressure*ad;work+=abs(pressure*(N@jump[:,1]))*np.linalg.norm(ar)
  nativef=np.array(enf[eid][0],float).reshape(-1,3)*1e6;force=np.sum(nativef[:4],axis=0);tforce=np.sum(nativef[8:12],axis=0)
  # Fixed slot interpretation is valid only for Gauss contact. Preserve this
  # diagnostic but never promote it to a projected-contact force measurement.
  forces+=force;targetforces+=tforce;pforce_ref+=fr;pforce_def+=fd
  faces.append(dict(element=eid,target=f['target'],coordinates_m=xx.tolist(),deformed_coordinates_m=xd.tolist(),native_raw_pressure_Pa=raw.tolist(),reported_location='Nearest Gauss record' if m['k4']==0 else 'Contact-node record; projection is averaged over overlap for KEYOPT4=3/4',reconstructed_Q1_corner_pressure_Pa=pc.tolist(),native_penetration_m=nativep.tolist(),native_status=stat.tolist(),geometric_nodal_gap_m=jump[:,1].tolist(),raw_native_ENF_MN=enf[eid][0].tolist(),UNQUALIFIED_fixed_slot_ENF_first4_N=force.tolist(),UNQUALIFIED_fixed_slot_ENF_target_N=tforce.tolist(),pressure_reference_force_vector_N=fr.tolist(),pressure_deformed_force_vector_N=fd.tolist(),native_CNFX_CNFY_CNFZ=[float(v)*1e6 for v in mn[eid][0][42:45]],native_target_ID_float_records=mn[eid][0][45:49].tolist(),target_ID_validation='Generated/native connectivity matched; misc float IDs not used for association',area_m2=A,pressure_Linf_to_reference=ae))
 # The native FSUM CONT total uses actual internal connectivity, not guessed
 # target slots. FSUM on target-only nodes is NOT a target-force measurement.
 force_rows=[]
 for file in HERE.glob('NATIVE_FSUM_FORCE*.csv'):
  with file.open() as handle:force_rows+=list(csv.DictReader(handle))
 measured=[f for f in force_rows if f['name']==name and f['side']=='LOWER']
 if len(measured)!=1:raise ValueError('Missing or ambiguous native contact-side FSUM; run read-only probe')
 forces=np.array([float(measured[0][a]) for a in ['FX','FY','FZ']])
 solid_interface=[]
 for body,key in [(0,'nodes'),(1,'upper')]:
  node_set={a for f in m['faces'] for a in f[key]};v=np.zeros(3)
  for e in m['solids']:
   if e['body']!=body:continue
   values=enf[e['id']][0].reshape(-1,3)
   for j,n in enumerate(e['nodes']):
    if n in node_set:v+=values[j]*1e6
  solid_interface.append(v)
 targetforces=-solid_interface[1]
 for iset in range(r.nsets):
  hist=records(r,'EMN',iset)
  for f in m['faces']:maxsd=max(maxsd,float(max(abs(hist[f['id']][0][159:163]))))
 for e in m['solids']:
  xd=np.array([X[a]+U[a] for a in e['nodes']])
  for a in [-1,-G,G,1]:
   for b in [-1,-G,G,1]:
    for c in [-1,-G,G,1]:
     N,d=shape3([a,b,c]);J=xd.T@d;val=np.linalg.det(J)/np.prod(np.linalg.norm(J,axis=0));Jmin=min(Jmin,float(val))
 # Affine analytical solution transformed for the orientation test.
 refs={}
 for a,x in X.items():refs[a]=np.array([m['material']['nu']*p0/m['material']['E_Pa']*x[0],-p0/m['material']['E_Pa']*(x[1]+m['H_m']),m['material']['nu']*p0/m['material']['E_Pa']*x[2]])
 den=2*m['H_m']*p0/m['material']['E_Pa'];disperr=max(np.linalg.norm(U[a]-refs[a]) for a in U)/den
 solidenergy=sum(float(eng[e['id']][0][1])*1e6 for e in m['solids']);contactenergy=sum(float(eng[f['id']][0][1])*1e6 for f in m['faces']);extwork=.5*sum(float(f)*U[int(a)][1] for a,f in m['force_N'].items());energyref=p0**2/m['material']['E_Pa']*m['L_m']**2*m['H_m']
 out=(folder/'solver.out').read_text(errors='replace');err=(folder/'patch.err').read_text(errors='replace');applied=np.array([0.,sum(m['force_N'].values()),0.])
 converged='RUN COMPLETED' in out and bool(re.search(r'SUBSTEP\s+\d+\s+COMPLETED',out)) and float(r.time_values[-1])==1.
 fallback=bool(re.search(r'(?:switch\w*|chang\w*|convert\w*)[^\n]*(?:penalty)',out,re.I))
 result=dict(name=name,n=m['n'],KEYOPT2=m['k2'],KEYOPT4=m['k4'],time=1.,exit_code=ex['exit_code'],errors=ex['errors'],warnings=ex['warnings'],elapsed_s=ex['elapsed_s'],solver_converged=converged,penalty_fallback_detected=fallback,contact_faces=len(faces),solid_elements=len(m['solids']),pressure_reference_Pa=p0,native_pressure_min_Pa=min(min(f['native_raw_pressure_Pa']) for f in faces),native_pressure_max_Pa=max(max(f['native_raw_pressure_Pa']) for f in faces),mesh_aware_corner_pressure_min_Pa=min(min(f['reconstructed_Q1_corner_pressure_Pa']) for f in faces),mesh_aware_corner_pressure_max_Pa=max(max(f['reconstructed_Q1_corner_pressure_Pa']) for f in faces),pressure_reference_L1=tot1/totA,pressure_reference_L2=float(np.sqrt(tot2/totA)),pressure_reference_Linf=maxe,reference_area_m2=totA,pressure_integrated_force_N=float(-pforce_ref[1]),deformed_pressure_integrated_force_N=float(-pforce_def[1]),native_contact_force_N=float(-forces[1]),native_target_force_N=float(targetforces[1]),pressure_vs_native_force_relative=float(np.linalg.norm(pforce_ref-forces)),pair_action_reaction_relative=float(np.linalg.norm(forces+targetforces)),support_reaction_vector_N=RF.tolist(),applied_force_vector_N=applied.tolist(),support_balance_relative=float(np.linalg.norm(RF+applied)),max_native_penetration_m=float(pene),max_geometric_penetration_m=float(gapmax),max_pressure_gap_work_fraction=float(work/energyref),min_deformed_scaled_Jacobian=Jmin,reference_displacement_relative=float(disperr),native_solid_strain_energy_J=solidenergy,native_contact_energy_J=contactenergy,load_ramp_external_work_J=float(extwork),analytical_strain_energy_J=energyref,work_balance_relative=float(abs(extwork-solidenergy-contactenergy)/extwork),automatic_stabilization_off='KEYOPT,3,15,1' in (folder/'patch.inp').read_text(),max_saved_SDAMP=maxsd,all_contact_closed=all(s in [2,3] for f in faces for s in f['native_status']),native_result_sha256=digest,native_deck_sha256=sha(folder/'patch.inp'),source_RST=rst.relative_to(HERE).as_posix(),mesh_geometry_validated=True,provenance='NATIVE_FIELDS_PLUS_LABELLED_Q1_SURFACE_RECONSTRUCTION',native_pressure_smoothing=False,full_native_condition_number='NOT_RECOVERED',exact_internal_projected_points='NOT_EXPORTED; matching flat affine patch independently checks gap, no curved-face claim')
 result['native_contact_force_method']='Native POST1 FSUM,,CONT on selected contact-side node set'
 result['native_generated_internal_nodes_excluded_from_displacement_reference']=len(internal)
 result['internal_node_provenance']='Solver-generated Lagrange internal nodes are not physical solid coordinates/displacements; raw nodal result values are not interpreted as metres'
 result['target_force_method']='Opposite native SOLID185 interface ENF sum; derived action/reaction cross-check, not FSUM target-only output'
 result['native_FSUM_evidence']=measured[0]
 result['native_solid_interface_ENF_vectors_N']=[v.tolist() for v in solid_interface]
 result['native_solid_vs_contact_balance_relative']=float(np.linalg.norm(solid_interface[0]+forces))
 result['admission']=gate(result)
 if sha(rst)!=digest:raise ValueError('Native file changed')
 dest=folder/'ANALYSIS_V2';dest.mkdir(exist_ok=False)
 save(dest/'NATIVE_FIELDS.json',dict(result=result,faces=faces,nodes=[dict(id=a,X_m=X[a].tolist(),U_m=U[a].tolist()) for a in X],solver_warning_text=err))
 save(dest/'RESULTS.json',result);print(json.dumps(load(dest/'RESULTS.json')),flush=True);return result
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('name');arg=a.parse_args();one(arg.name)
