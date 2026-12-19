from common import *
import subprocess,re,shutil
def main():
 r=subprocess.run([sys.executable,'-B',str(HERE/'test_operators.py')],cwd=HERE,capture_output=True,text=True);note(HERE/'TEST_RESULTS.log',r.stdout+r.stderr)
 count=int(re.search(r'Ran (\d+) tests',r.stderr).group(1));save(HERE/'TEST_RESULTS.json',dict(new_methods=count,new_exit_code=r.returncode,prior_methods=34,prior_log='PRIOR_VERIFICATION.log',test_categories='Synthetic/adverse format and mechanics checks plus actual native operator/load checks; not physical validation'))
 if r.returncode:raise ValueError('New checks failed')
 audit=HERE/'STAGE6C4_EXECUTION_AUDIT.md';old=audit.read_text();new=old.replace('-np2 -m1024','-np 2 -m 1024').replace('test_operators.py:16 analytical, adverse and actual-native checks;','test_operators.py:16 initial,18 final analytical/adverse/actual-native checks after adding native-value precision regressions;')
 new+='\nFinal evidence review: native boundary pressure is exactly0at5shared-front locations and tiny nonzero at19prescribed locations,max0.022010434364Pa. The initial unsealed all-zero wording was rejected by direct classification. Corrected reports retain every raw value; old drafts and hashes are in DRAFTS_BEFORE_BOUNDARY_VALUE_CORRECTION and BOUNDARY_VALUE_CORRECTION_LOG.json. No threshold or native field changed.\n\nIndependent deterministic-random-start eigenvalue recheck: spectral_recheck.py,seed60642. N8/N12 condition differences2.43e-14/6.44e-15 relative; residual-derived conditional numerical uncertainty3.86e-9/1.05e-7 relative. This is numerical eigensolver evidence,not a physical prediction interval.\n'
 note(HERE/'AUDIT_ADDITIONS_BEFORE_FINAL.txt',old);audit.write_text(new,encoding='utf-8')
 p=HERE/'NEXT_EXECUTABLE_ACTIONS.md';s=p.read_text();p.write_text(s.replace('16new operator checks','18new operator checks'),encoding='utf-8')
 p=HERE/'FOURTEEN_STAGE_STATUS.json';data=load(p)
 for stage in data:
  if stage['stage']==6:stage.update(current_increment=HERE.name,current_native_FE_solves=0,current_native_AUX2_exports=5,current_gate='REJECTED',current_native_operator_evidence='Native active row count21/45; conditioning exported and assessed; pressure criteria not waived')
 p.write_text(json.dumps(data,indent=2),encoding='utf-8')
 with (HERE/'FAILURE_REGISTER.csv').open('a',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=['id','status','reason','evidence']);w.writerow(dict(id='BOUNDARY_PRESSURE_PRECISION',status='CORRECTED_UNSEALED_REPORT_NOT_NATIVE_DATA',reason='Strict all-zero testFALSE:5exactzero,19nonzero,max0.022010434364Pa. Draft wording corrected; raw values/failed assertions preserved.',evidence='BOUNDARY_VALUE_CORRECTION_LOG.json'))
 save(HERE/'FINAL_COUNTS.json',dict(new_native_FE_solves=0,new_native_AUX2_processes=2,native_matrices_exported=5,prior_stage6C4_native_FE_solves=8,prior_stage6C4_POST1_processes=2,new_regression_methods=count,prior_regression_methods=34,capsule_structural_IDs_historical_conditional=4,capsule_contact_qualified=0,capsule_fracture_qualified=0,rupture_qualified=0,hydraulic_connected=0,CFD_admitted=0,completed_production_Fluent=0,experimentally_validated=0,Gate6A='REJECTED'))
 print('Final',count,'new tests pass; prior34passed; no new FE solves; all case gates preserved.')
if __name__=='__main__':main()
