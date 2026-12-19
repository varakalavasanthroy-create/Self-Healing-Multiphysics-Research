"""One controlled original-BVP formulation diagnostic; no physical BC released."""
from common import *
from native import solve
import numpy as np,re,shutil
def prepare():
 if load(HERE/'PATCH_QUALIFICATION.json')['decision']!='PASS':raise ValueError('Patch prerequisite failed')
 name='ORIGINAL_CYLINDER_PURE_LM';folder=HERE/'NATIVE_CONTACT_ATTEMPTS'/name;folder.mkdir(exist_ok=False)
 src=PRIOR/'native_input_decks/compression_s1_fkn1/crack.inp';text=src.read_text();prefix=text.split('\nSOLVE\n')[0]
 if not all(x in prefix for x in ['KEYOPT,3,2,0','KEYOPT,3,4,0','KEYOPT,3,12,0','R,1,,,1,-5e-10']):raise ValueError('Unexpected original formulation')
 new=prefix.replace('/FILNAME,crack','/FILNAME,patch').replace('KEYOPT,3,2,0','KEYOPT,3,2,4').replace('KEYOPT,3,4,0','KEYOPT,3,4,1').replace('NROPT,FULL','NROPT,FULL\nEQSLV,SPARSE')+'\nSOLVE\nFINISH\nSAVE\n/POST1\nSET,LAST\nPRRSOL\nPRESOL,CONT\nPRENERGY\nFINISH\n/EXIT,NOSAVE\n'
 # Exact same geometry/material/loads/essential constraints; not node deletion.
 invariant=lambda s:[v for v in s.splitlines() if re.match(r'^(N,|EN,|D,|MP,|F,|R,|NLGEOM,)',v)]
 if invariant(new)!=invariant(prefix):raise ValueError('Original physical problem changed')
 note(folder/'patch.inp',new);shutil.copyfile(PRIOR/'native_input_decks/compression_s1_fkn1/pairing.json',folder/'pairing.json')
 save(folder/'model.json',dict(name=name,input_sha256=sha(folder/'patch.inp'),source_sha256=sha(src),original_physical_commands_identical=True,kind='ORIGINAL_HOMOGENEOUS_CYLINDER_NOT_CAPSULE_PATCH',k2=4,k4=1))
 save(HERE/'ORIGINAL_TRANSFER_PLAN.json',dict(utc=now(),name=name,input_sha256=sha(folder/'patch.inp'),source=str(src.relative_to(ROOT)),source_sha256=sha(src),maximum_solves=1,changes=['KEYOPT2 0->4','KEYOPT4 0->1','Explicit sparse solver','Jobname/output only'],unchanged=['All nodes/elements','SOLID185 enhanced strain','E3.4GPa nu.35','All prescribed affine displacement DOFs','FKN1 FTOLN0.5nm','Frictionless unilateral behavior','Default baseline damping settings'],hypothesis='Original constrained/shared contact nodes can cause automatic penalty fallback or an unidentifiable multiplier component. This diagnostic tests native handling without releasing physical BCs.',acceptance='No coarse diagnostic can overturn original three-mesh rejection. Any native fallback/overconstraint blocks adoption. No further original refinement planned.'))
 return name
def analyze():
 from ansys.mapdl import reader
 name='ORIGINAL_CYLINDER_PURE_LM';folder=HERE/'NATIVE_CONTACT_ATTEMPTS'/name;r=reader.read_binary(folder/'patch.rst');iset=r.nsets-1
 ids,values,nn=r.element_solution_data(iset,'EMS');p={int(e):np.array(v[:4],float)*1e6 for e,v in zip(ids,values) if v is not None};ids,values,nn=r.element_solution_data(iset,'EMN');mn={int(e):np.array(v,float) for e,v in zip(ids,values) if v is not None};pairs=load(folder/'pairing.json');E=3.4e9;nu=.35;p0=E*(1-nu)/((1+nu)*(1-2*nu))*.001
 rows=[]
 for pair in pairs:
  eid=pair['contact_element'];rows.append(dict(element=eid,lower=pair['lower'],upper=pair['upper'],native_pressure_Pa=p[eid].tolist(),status=mn[eid][:4].tolist(),native_penetration_m=mn[eid][8:12].tolist(),provenance='UNSMOOTHED_NATIVE_NODAL_RECORDS'))
 out=(folder/'solver.out').read_text(errors='replace');err=(folder/'patch.err').read_text(errors='replace');press=np.concatenate([p[f['contact_element']] for f in pairs]);fallback=[line.strip() for line in out.splitlines() if any(w in line.lower() for w in ['overconstrain','switch','lagrange','penalty'])]
 save(folder/'ORIGINAL_DIAGNOSTIC_RESULT.json',dict(time=float(r.time_values[iset]),exit_code=load(folder/'execution.json')['exit_code'],errors=err.count('*** ERROR ***'),warnings=err.count('*** WARNING ***'),pressure_min_Pa=float(press.min()),pressure_max_Pa=float(press.max()),conditional_affine_reference_Pa=p0,native_nodal_reference_Linf=float(max(abs(press-p0))/p0),solver_messages=fallback,source_RST_sha256=sha(folder/'patch.rst'),source_deck_sha256=sha(folder/'patch.inp'),native_fields=rows,original_Gate6A='REJECTED',frictionless_patch_not_capsule=True,adoption='NOT_ADMITTED; inspect native overconstraint/fallback messages and boundary pressure. A single coarse result cannot establish original convergence.'))
 print(json.dumps({k:v for k,v in load(folder/'ORIGINAL_DIAGNOSTIC_RESULT.json').items() if k not in ['native_fields','solver_messages']}));print(err)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--analyze',action='store_true');a=p.parse_args()
 if a.analyze:analyze()
 else:solve(prepare(),original=True)
