"""Evaluate unchanged prospective numerical criteria; no production-case promotion."""
import json,csv,re,subprocess,sys,os
import numpy as np
from common import HERE,PRIOR,save,sha,utc
def main():
    c=json.loads((HERE/'criteria.json').read_text());s=json.loads((HERE/'J_SUMMARY.json').read_text());fine=[r for r in s if r['level']==2]
    assert len(fine)==4
    p=subprocess.run([sys.executable,'-m','unittest','test_domain_j','-v'],cwd=HERE,capture_output=True,text=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    (HERE/'TEST_RESULTS.log').write_text(p.stdout+p.stderr)
    numerical=[]
    def item(name,passed,evidence,details):
        numerical.append(dict(criterion=name,outcome='PASS' if passed else 'REJECTED',evidence=evidence,details=details))
    item('source_integrity',json.loads((HERE/'STAGE4_REAUDIT.json').read_text())['manifest_files']==711,'STAGE4_REAUDIT.json','711 prior sealed files, archive CRC,26 attempts and255+255 hashes checked')
    item('regression_and_integration',p.returncode==0,'TEST_RESULTS.log','18 meaningful methods: interpolation,quadrature,units,rigid modes,frame,front,q,adverse inputs; initial2 failures preserved and corrected')
    allrows=list(csv.DictReader((HERE/'J_CONTOUR_AND_FRONT_DISTRIBUTIONS.csv').open()));jf=[r for r in allrows if '_L2_' in r['case']]
    item('fine_reference',all(r['max_reference_error']<=c['fine_J_reference_error_max'] for r in fine),'J_SUMMARY.json',{'max_relative_error':max(r['max_reference_error'] for r in fine)})
    item('native_consistency',max(float(r['native_J_difference']) for r in jf)<=c['fine_J_native_error_max'],'J_CONTOUR_AND_FRONT_DISTRIBUTIONS.csv',{'max_relative_difference':max(float(r['native_J_difference']) for r in jf),'native_domains_identical':False})
    item('domain_independence',all(r['domain_spread_max']<=c['fine_domain_spread_max'] for r in fine),'J_SUMMARY.json',{'max_spread':max(r['domain_spread_max'] for r in fine)})
    item('mesh_trend',all(r['fine_middle_change']<=c['fine_middle_change_max'] and r['fine_error_less_than_coarse'] for r in fine),'J_SUMMARY.json',{'max_fine_middle':max(r['fine_middle_change'] for r in fine),'not_claimed':'Asymptotic convergence order or singular point stress accuracy'})
    item('quadrature_stability',all(r['quadrature_4_vs_3_max']<=c['quadrature_4_vs_3_change_max'] for r in fine),'J_SUMMARY.json',{'max_change':max(r['quadrature_4_vs_3_max'] for r in fine)})
    item('reconstructed_field_equivalence',all(r['field_consistency']['relative_energy_error']<=c['fine_reconstructed_native_energy_error_max'] and r['field_consistency']['annular_mean_stress_error']<=c['fine_annular_mean_stress_error_max'] for r in fine),'independent_runs/*/order4/field_consistency.json','Bounded approximation to enhanced-strain solution, not exact recovery of inaccessible internal modes')
    item('domain_geometry_material_axes',all(float(r['minimum_scaled_jacobian'])>0 and float(r['J_N_m'])>0 for r in allrows),'INDEPENDENT_DOMAIN_J_RESULTS.csv','Adjacency-connected q support,material1,positive Jacobians,straight front,orthogonal local axes,zero q on noncrack external boundary checked in executable code')
    e=json.loads((HERE/'ENERGY_RELEASE_CHECK.json').read_text());last=e['checks'][-1]
    er=json.loads((HERE/'ENERGY_NATIVE_RESULTS.json').read_text())
    item('independent_energy_release',last['G_vs_J_error']<=c['energy_release_vs_J_error_max'] and last['half_step_change']<=c['energy_release_half_step_change_max'] and max(r['half_work_relative_error'] for r in er)<=c['native_energy_vs_half_reaction_work_error_max'],'ENERGY_RELEASE_CHECK.json',{'coverage':'New3D plane-strain ModeI only; distinct from Stage4 prescribed-end problem','fine_G_J_difference':last['G_vs_J_error'],'half_step_change':last['half_step_change'],'ENG_ETABLE_match':max(r['ENG_vs_native_ETABLE_max_relative_error'] for r in er)})
    official=(HERE/'official_VM256_2D_SET_A02/official_values.txt').read_text()
    K=float(re.search(r'\n K\s+([-+\d.E]+)',official).group(1));J=float(re.search(r'\n J\s+([-+\d.E]+)',official).group(1))
    item('documented_native_diagnostic',abs(K-1)<.02 and abs(J/.303e-7-1)<.05,'official_VM256_2D_SET_A02/official_values.txt',{'K_psi_sqrt_in':K,'J_psi_in':J,'J_reference_psi_in':.303e-7,'original_no_SET_attempt':'REJECTED_POST1_DATA_NOT_LOADED','activated_element_members':'NOT_EXPORTED'})
    accepted=all(r['outcome']=='PASS' for r in numerical)
    gate=dict(execution_id='stage5_20261116_05',utc=utc(),criteria_sha256=sha(HERE/'criteria.json'),
        homogeneous_benchmark=dict(outcome='PASS' if accepted else 'REJECTED',scope='Stationary homogeneous straight-front isotropic small-strain domain-J extraction for the tested mesh/BC classes only',route='Independently validated alternative domains; NOT native membership identity',criteria=numerical,uncertainty='Reference/mesh/domain/quadrature/field-reconstruction discrepancies quantified; no statistical confidence or material uncertainty inferred',warnings='High-aspect tip prisms not generally approved. Bounded integral J only; native pointwise tip stress, arbitrary fronts and heterogeneous CINT are outside this PASS'),
        native_CINT_membership=dict(outcome='BLOCKED',reason='Empty lists persist even in official benchmark with nonzero verified native K/J. Output visibility/state retention limitation likely; exact internal cause unproved; no identity claim'),
        contact_qualification=dict(outcome='BLOCKED',reason='No new contact solve; historical2GPa linear shear trials lack native contact fields; common1.5GPa workflow preparation only'),
        heterogeneous_capsule_fracture=dict(outcome='BLOCKED',reason='Homogeneous integral does not qualify heterogeneous crossing contours/contact/HSFLD242'),
        rupture=dict(outcome='BLOCKED',reason='Approximately6um intact ligament; missing calibrated shell/matrix/interface damage and native breach'),
        CFD_admission=dict(outcome='BLOCKED',admitted_cases=0,reason='No breach/core-to-crack connected native hydraulic domain'),
        experimental_validation=dict(outcome='BLOCKED',status='NONE'),new_native_solves=13,new_capsule_solves=0)
    save(HERE/'FRACTURE_ADMISSION.json',gate)
    rows=list(csv.DictReader((PRIOR/'CORRECTED_240_CASE_REGISTRY.csv').open()));assert len(rows)==240
    for r in rows:
        r.update(homogeneous_numerical_benchmark_verification='SEPARATE_METHOD_PASS' if accepted else 'SEPARATE_METHOD_REJECTED',homogeneous_evidence='FRACTURE_ADMISSION.json; no casewise result inheritance',capsule_structural_execution='CONDITIONAL_SOLVED' if r['solved']=='True' else 'NOT_EXECUTED',capsule_fracture_qualification='BLOCKED',contact_qualification='BLOCKED_NOT_QUALIFIED',capsule_breach_rupture='NOT_DEMONSTRATED',hydraulic_connection='NOT_DEMONSTRATED',Fluent_admission='BLOCKED',CFD_completion='NOT_EXECUTED',cure_model_qualification='BLOCKED_MISSING_FORMULATION_CALIBRATION',mechanical_recovery='BLOCKED_MISSING_CALIBRATION',experimental_validation='PENDING_EXPERIMENTAL_EVIDENCE')
    assert len({r['case_id'] for r in rows})==240
    with (HERE/'CORRECTED_240_CASE_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('Homogeneous benchmark',gate['homogeneous_benchmark']['outcome'],'; native membership unresolved; capsule/rupture/CFD remain blocked')
if __name__=='__main__':main()
