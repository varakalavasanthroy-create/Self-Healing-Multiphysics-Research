"""Independent result reduction, signed fracture metrics and convergence gates."""
import csv
import json
import math
from pathlib import Path
import statistics

HERE=Path(__file__).resolve().parent

def read(path):
    with path.open() as f:return list(csv.DictReader(f))

def csvwrite(path,rows):
    if not rows:return
    context=json.loads((HERE/'RUN_CONTEXT.json').read_text())
    with path.open('w',newline='',encoding='utf-8') as f:
        fields=list(dict.fromkeys(k for r in rows for k in r))+['execution_id','created_utc','input_configuration']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow(dict(r,**{k:context[k] for k in ['execution_id','created_utc','input_configuration']}))

def crack(folder):
    state=json.loads((folder/'execution.json').read_text())
    if state['status']!='SOLVED_NOT_YET_NUMERICALLY_VERIFIED' or state['kind']!='crack':return
    m=json.loads((folder/'manifest.json').read_text());K=m['K_Pa_sqrt_m'];E=m['E_Pa'];nu=m['nu'];mu=E/(2*(1+nu))
    G=(1-nu**2)/E*(K[0]**2+K[1]**2)+K[2]**2/(2*mu)
    nodes={int(n):v for n,v in m['nodes'].items()}
    table=[{k:float(v) for k,v in r.items()} for r in read(folder/'fracture.csv')]
    tipids={int(r['tip_node']) for r in table};tip=min(tipids,key=lambda n:abs(nodes[n][2]))
    central=[r for r in table if int(r['tip_node'])==tip and r['contour']>=3]
    if len(central)!=4:raise ValueError('Expected four central contours 3..6')
    keys=['KI_Pa_sqrt_m','KII_Pa_sqrt_m','KIII_Pa_sqrt_m'];ref=max(abs(k) for k in K)
    means=[statistics.mean(r[k] for r in central) for k in keys];J=statistics.mean(r['J_J_m2'] for r in central)
    error=max(abs(x-k)/ref for x,k in zip(means,K));spread=max((max(r[k] for r in central)-min(r[k] for r in central))/ref for k in keys)
    jspread=(max(r['J_J_m2'] for r in central)-min(r['J_J_m2'] for r in central))/G
    squared_error=squared_ref=0.;interior=0;boundary=set(m['boundary_nodes'])
    for row in read(folder/'displacement.csv'):
        n=int(float(row['node']))
        if n in boundary:continue
        _,_,_,r,t=nodes[n]
        if r<=0:continue
        kap=3-4*nu;A=math.sqrt(r/(2*math.pi))/(2*mu);sh=math.sin(t/2);ch=math.cos(t/2);ct=math.cos(t)
        exact=[A*(K[0]*ch*(kap-ct)+K[1]*sh*(kap+ct+2)),
               A*(K[0]*sh*(kap-ct)-K[1]*ch*(kap+ct-2)),4*A*K[2]*sh]
        observed=[float(row[k]) for k in ['ux_m','uy_m','uz_m']]
        squared_error+=sum((x-y)**2 for x,y in zip(observed,exact));squared_ref+=sum(x*x for x in exact);interior+=1
    return dict(case=folder.name,family=state['family'],mesh_level=state['mesh_level'],radius_m=m['radius_m'],depth_m=m['depth_m'],
      nodes=len(nodes),elements=len(m['elements']),central_tip=tip,contours='3..6',KI_reference=K[0],KII_reference=K[1],KIII_reference=K[2],
      KI_FE=means[0],KII_FE=means[1],KIII_FE=means[2],signed_SIF_max_normalized_error=error,SIF_contour_spread=spread,
      J_reference_J_m2=G,J_FE_J_m2=J,J_relative_error=abs(J-G)/G,J_contour_spread=jspread,
      interior_displacement_relative_L2=math.sqrt(squared_error/squared_ref),interior_nodes=interior,
      warning_count=state['solver_warning_markers'],solver_error_count=state['solver_error_markers'],
      metric_gate=error<=.05 and spread<=.05 and abs(J-G)/G<=.05 and jspread<=.05,
      scope='CAPSULE_FREE_LEADING_FIELD; high axial aspect ratios require restrictions; not target specimen')

def main():
    checks=sorted((HERE/'analytical_checks').glob('exec_*/engineering_checks.json'),key=lambda p:p.stat().st_mtime)
    if not checks:raise ValueError('No successful MATLAB comparison')
    result=json.loads(checks[-1].read_text());cap=result['capsuleComparisons']
    if isinstance(cap,dict):cap=[cap]
    csvwrite(HERE/'ANSYS_STRUCTURAL_ANALYTICAL_COMPARISON.csv',cap)
    cr=[r for p in sorted((HERE/'raw_solver').glob('cra_*')) if (p/'execution.json').exists() and (r:=crack(p))]
    csvwrite(HERE/'ANSYS_CRACK_ANALYTICAL_COMPARISON.csv',cr)
    refinement=[]
    newer=[r for r in cap if r.get('generatorVersion')=='v3' and r['domainFactor']==40]
    newer.sort(key=lambda r:r['meshLevel'])
    capgate=False;domaingate=False
    if len(newer)==3:
        for before,after in zip(newer,newer[1:]):
            refinement.append(dict(kind='capsule_mesh',before=before['caseName'],after=after['caseName'],
              pressure_change=abs(after['FECoreGaugePressure_Pa']-before['FECoreGaugePressure_Pa'])/abs(after['FECoreGaugePressure_Pa']),
              displacement_RMS_change=abs(after['FEShellDisplacementRMS_m']-before['FEShellDisplacementRMS_m'])/after['FEShellDisplacementRMS_m'],
              stress_RMS_change=abs(after['FEStressTensorRMS_Pa']-before['FEStressTensorRMS_Pa'])/after['FEStressTensorRMS_Pa']))
        fine=newer[-1];last=refinement[-1]
        capgate=all(last[k]<=.02 for k in ['pressure_change','displacement_RMS_change','stress_RMS_change']) and fine['pressureRelativeError']<=.005 and fine['displacementRelativeL2']<=.01 and fine['stressCentroidRelativeRMS']<=.02 and fine['closureNormalizedResidual']<=1e-8
        domain=sorted([r for r in cap if r['meshLevel']==2 and (r.get('generatorVersion')=='v3' or r['domainFactor']==20)],key=lambda r:r['domainFactor'])
        for before,after in zip(domain,domain[1:]):
            refinement.append(dict(kind='capsule_fixed_inner_domain',before=before['caseName'],after=after['caseName'],
              pressure_change=abs(after['FECoreGaugePressure_Pa']-before['FECoreGaugePressure_Pa'])/abs(after['FECoreGaugePressure_Pa']),
              displacement_RMS_change=abs(after['FEShellDisplacementRMS_m']-before['FEShellDisplacementRMS_m'])/after['FEShellDisplacementRMS_m'],
              stress_RMS_change=abs(after['FEStressTensorRMS_Pa']-before['FEStressTensorRMS_Pa'])/after['FEStressTensorRMS_Pa']))
        domaingate=len(domain)==3 and all(refinement[-1][k]<=.01 for k in ['pressure_change','displacement_RMS_change','stress_RMS_change'])
    for mode in ['I','II','III']:
        group=sorted([r for r in cr if r['family']==mode and math.isclose(r['radius_m'],.001) and math.isclose(r['depth_m'],.002)],key=lambda r:r['mesh_level'])
        for before,after in zip(group,group[1:]):
            refinement.append(dict(kind='crack_'+mode,before=before['case'],after=after['case'],
              pressure_change='',displacement_RMS_change='',stress_RMS_change='',
              J_change=abs(after['J_FE_J_m2']-before['J_FE_J_m2'])/abs(after['J_FE_J_m2']),
              SIF_change=max(abs(after[k]-before[k]) for k in ['KI_FE','KII_FE','KIII_FE'])/max(abs(after[k]) for k in ['KI_reference','KII_reference','KIII_reference'])))
    base=next((r for r in cr if r['family']=='I' and r['mesh_level']==2 and math.isclose(r['radius_m'],.001) and math.isclose(r['depth_m'],.002)),None)
    if base:
        for after in cr:
            if after['family']!='I' or after['mesh_level']!=2 or after is base:continue
            refinement.append(dict(kind='crack_geometric_extent',before=base['case'],after=after['case'],
              pressure_change='',displacement_RMS_change='',stress_RMS_change='',
              J_change=abs(after['J_FE_J_m2']-base['J_FE_J_m2'])/abs(after['J_FE_J_m2']),
              SIF_change=max(abs(after[k]-base[k]) for k in ['KI_FE','KII_FE','KIII_FE'])/base['KI_reference']))
    csvwrite(HERE/'ANSYS_STRUCTURAL_MESH_CONVERGENCE.csv',refinement)
    summary=dict(latest_matlab_checks=str(checks[-1].relative_to(HERE)),capsule_cases=len(cap),crack_cases=len(cr),
      capsule_mesh_metric_gate=bool(capgate),capsule_domain_metric_gate=bool(domaingate),
      crack_all_metric_gates=all(r['metric_gate'] for r in cr) if cr else False,
      crack_mesh_change_gate=all(r['J_change']<=.02 and r['SIF_change']<=.02 for r in refinement if r['kind'] in {'crack_I','crack_II','crack_III'}),
      crack_extent_change_gate=all(r['J_change']<=.01 and r['SIF_change']<=.01 for r in refinement if r['kind']=='crack_geometric_extent'),
      target_structural_gate='NOT_MET: no crack-capsule interaction/activation/interface validation',
      target_cfd_gate=False,physical_validation='NOT_COMPLETED',
      crack_quality='Aspect-ratio warnings retained; axial elongation in z-invariant fixture is not accepted for target 3D crack/capsule use')
    (HERE/'NUMERICAL_GATE_SUMMARY.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
    print(json.dumps([{k:r[k] for k in ['family','mesh_level','signed_SIF_max_normalized_error','J_relative_error','SIF_contour_spread','J_contour_spread','interior_displacement_relative_L2']} for r in cr],indent=2))

if __name__=='__main__':main()
