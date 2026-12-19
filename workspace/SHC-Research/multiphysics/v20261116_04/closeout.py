from pathlib import Path
import json,csv,zipfile,shutil,subprocess,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run import HERE,ROOT,save
from integrity import verify,sha
def main():
 # True archive extraction, independent from the original Windows location.
 p=HERE/'portable_integrity.zip'
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
  for f in [HERE/'integrity.py',HERE/'BASELINE_RELATIVE.json']+list((HERE/'source_snapshot').rglob('*')):
   if f.is_file():z.write(f,f.relative_to(HERE))
 clean=HERE/'clean_zip_extracted';clean.mkdir(exist_ok=False)
 with zipfile.ZipFile(p) as z:z.extractall(clean)
 result=subprocess.run([sys.executable,'integrity.py'],cwd=clean,capture_output=True,text=True);(HERE/'clean_extraction.log').write_text(result.stdout+result.stderr);assert result.returncode==0
 test=json.loads((HERE/'PORTABILITY_TEST_RESULTS.json').read_text());test['clean_zip_extraction']={'exit_code':result.returncode,'output':result.stdout.strip()};save(HERE/'PORTABILITY_TEST_RESULTS.json',test)
 old=ROOT/'multiphysics/v20261116_03';registry=list(csv.DictReader((HERE/'CORRECTED_240_CASE_REGISTRY.csv').open()));assert len(registry)==240 and len({x['case_id'] for x in registry})==240
 save(HERE/'REGISTRY_PARITY.json',{'case_count':240,'unchanged_csv':sha(HERE/'CORRECTED_240_CASE_REGISTRY.csv')==sha(old/'CORRECTED_240_CASE_REGISTRY.csv'),'unchanged_workbook':sha(HERE/'CORRECTED_240_CASE_REGISTRY.xlsx')==sha(old/'CORRECTED_240_CASE_REGISTRY.xlsx'),'reason':'No new matching capsule evidence; Stage3 case statuses preserved. Homogeneous verification cases are separate.','optimizer_tests':'Two archived optimizer tests remain EXCLUDED, never passed','capsule_definition_hashes':len({r['capsule_hash'] for r in registry})})
 values=json.loads((HERE/'HOMOGENEOUS_COMPARISONS.json').read_text())
 with (HERE/'HOMOGENEOUS_BENCHMARK/convergence.csv').open('w',newline='') as f:
  keys=['family','level','K_error_max','J_error_max','K_plateau_max','J_plateau_max','J_vs_native_K_error_max','numerical_reference_criteria_pass'];w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows([{k:r[k] for k in keys} for r in values])
 fig,ax=plt.subplots(1,2,figsize=(9,3.5),layout='constrained')
 for family in ['I','II','III','I_II_III']:
  v=[r for r in values if r['family']==family]
  ax[0].plot([r['level'] for r in v],[100*r['K_error_max'] for r in v],'o-',label=family);ax[1].plot([r['level'] for r in v],[100*r['J_error_max'] for r in v],'o-',label=family)
 for a,label in zip(ax,['Max normalized SIF error [%]','Max J reference error [%]']):a.set(xlabel='Mesh level',ylabel=label);a.set_xticks([0,1,2]);a.grid(alpha=.3);a.legend(fontsize=7)
 fig.suptitle('Homogeneous native benchmarks; activated-domain identity remains BLOCKED',fontsize=10);fig.savefig(HERE/'FRACTURE_DOMAIN_DIAGNOSTICS/reference_errors.png',dpi=150);plt.close(fig)
 diag=HERE/'FRACTURE_DOMAIN_DIAGNOSTICS';m=json.loads((HERE/'HOMOGENEOUS_BENCHMARK/I_L2_A02/manifest.json').read_text());nr=m['radial_cells'];R=m['radius_m'];theta=np.linspace(-np.pi,np.pi,200);fig,ax=plt.subplots(figsize=(5,5))
 for c in range(1,7):rad=R*(c/nr)**2;ax.plot(rad*np.cos(theta)*1e6,rad*np.sin(theta)*1e6,label=f'Independent ring{c}')
 ax.set(xlabel='x [um]',ylabel='y [um]',aspect='equal',title='Reconstructed radial domains\nNot native activated element sets');ax.legend(fontsize=7);fig.savefig(diag/'reconstructed_domains.png',dpi=150);plt.close(fig)
 for n in ['STAGE4_EXECUTION_AUDIT.md','NEXT_EXECUTABLE_ACTIONS.md']:
  with (HERE/n).open('a',encoding='utf-8') as f:f.write('\nNext smallest native diagnostic: `rtk proxy .venv\\Scripts\\python.exe multiphysics\\v20261116_04\\probe_umm.py`. It creates unused I_L0_UMM_A03, changes only the numerical domain method, preserves criteria, and tests whether native UMM exposes activated sets. It is not yet executed or admitted.\n')
 with (HERE/'FAILURE_REGISTER.csv').open('a',newline='') as f:
  w=csv.writer(f);w.writerow(['Stage4_native_domain_identity','BLOCKED','Native CINT LIST yielded headers without members; reconstruction identity not proved','multiphysics/v20261116_04/FRACTURE_ADMISSION.json',sha(HERE/'FRACTURE_ADMISSION.json')])
 # Final manifest/package omit regenerable equation factors and duplicate extraction.
 files=[]
 for folder,dirs,names in __import__('os').walk(HERE):
  dirs[:]=[d for d in dirs if d not in ['__pycache__','clean_zip_extracted','clean_extracted','node_modules']]
  for n in names:
   p=Path(folder,n)
   if p.suffix.lower() in ['.py','.m','.json','.csv','.md','.log','.out','.err','.txt','.inp','.rst','.xlsx','.png'] and p.name!='FINAL_MANIFEST.json':files.append(p)
 save(HERE/'FINAL_MANIFEST.json',[{'path':str(p.relative_to(HERE)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files])
 with zipfile.ZipFile(HERE/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in files+[HERE/'FINAL_MANIFEST.json']:z.write(p,p.relative_to(HERE))
 print('Closeout:255 offline/live backups,240 preserved case states,24 native benchmark attempts; domain gate BLOCKED')
if __name__=='__main__':main()
