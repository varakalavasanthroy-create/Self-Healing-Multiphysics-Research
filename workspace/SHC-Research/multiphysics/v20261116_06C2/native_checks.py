"""Read-only exact native target-ID export on copied DB/RST, no SOLVE."""
import shutil,json
from common import *
def main():
 shutil.copy2(B/'native_driver.py',HERE/'native_driver.py')
 source=B/'CORRECTED_NATIVE_CONTACT_ATTEMPTS/compression_s3_fkn1';out=HERE/'NATIVE_METADATA_PROBE';out.mkdir(exist_ok=False)
 for n in ['crack.db','crack.rst']:shutil.copy2(source/n,out/n)
 pairs=json.loads((source/'pairing.json').read_text())
 lines=['/CLEAR','RESUME,crack,db','/PREP7','/OUTPUT,contact_settings,txt','ETLIST,ALL','RLIST,ALL','CNCHECK,DETAIL','/OUTPUT','FINISH','/POST1','FILE,crack,rst','SET,LAST','*CFOPEN,target_ids,csv',"*VWRITE,'eid,i,j,k,l'",'%C']
 for p in pairs:
  e=p['contact_element'];lines +=[f'*GET,v{k},ELEM,{e},NMISC,{45+k}' for k in range(1,5)]
  lines +=[f'*VWRITE,{e},v1,v2,v3,v4',"(F12.0,4(',',F12.0))"]
 lines+=['*CFCLOS','/EXIT,NOSAVE'];(out/'crack.inp').write_text('\n'.join(lines)+'\n')
 save(out/'PROVENANCE.json',dict(kind='METADATA_READONLY_NO_SOLVE',source_db=str(source/'crack.db'),source_db_sha256=sha(source/'crack.db'),source_rst_sha256=sha(source/'crack.rst'),all_copied_before_native_access=True))
 from native_driver import solve
 solve(out)
 import numpy as np
 a=np.loadtxt(out/'target_ids.csv',delimiter=',',skiprows=1)
 assert len(a)==len(pairs)
 for row,pair in zip(a,pairs):assert row[0]==pair['contact_element'] and np.all(row[1:]==pair['target_element'])
 state=json.loads((out/'execution.json').read_text());state.update(status='METADATA_ONLY_COMPLETED',provenance='METADATA_READONLY_NO_SOLVE',new_solution=False,copied_source_rst_unchanged=sha(out/'crack.rst')==sha(source/'crack.rst'));save(out/'execution.json',state)
 save(HERE/'NATIVE_TARGET_ID_VERIFICATION.json',dict(rows=len(a),sample_identifiers_checked=len(a)*4,result='ALL_EXACT_INTEGER_TARGET_IDS_MATCH',method='Documented native *GET,ELEM,e,NMISC,46..49 written F12.0; no cast of approximate real IDs',RST_unchanged=state['copied_source_rst_unchanged']))
 print('Native integer target IDs verified; no native solve')
if __name__=='__main__':main()
