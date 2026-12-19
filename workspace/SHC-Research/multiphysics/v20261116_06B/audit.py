import csv,json,subprocess,sys,os,zipfile,re,shutil
import numpy as np
from ansys.mapdl import reader
from common import *
def shape(a,b):return .25*np.array([(1-a)*(1-b),(1+a)*(1-b),(1+a)*(1+b),(1-a)*(1+b)])
def measure(folder):
 r=reader.read_binary(folder/'crack.rst');last=r.nsets-1
 un,u=r.nodal_solution(last);_,u0=r.nodal_solution(0);um=dict(zip(un,u));u0=dict(zip(un,u0));xm=dict(zip(r.mesh.nnum,r.mesh.nodes))
 em,vals,_=r.element_solution_data(last,'EMN');mn=dict(zip(em,vals))
 raw=np.loadtxt(folder/'contact.csv',delimiter=',',skiprows=1);out=[]
 for pair,a in zip(json.loads((folder/'pairing.json').read_text()),raw):
  eid=pair['contact_element'];assert eid==int(a[0]);lo=np.array([xm[n] for n in pair['lower']]);hi=np.array([xm[n] for n in pair['upper']]);ul=np.array([um[n] for n in pair['lower']]);uh=np.array([um[n] for n in pair['upper']]);d=hi+uh-lo-ul
  normal=np.cross(lo[1]-lo[0],lo[2]-lo[0]);normal/=np.linalg.norm(normal);assert np.allclose(normal,[0,1,0]);assert np.max(np.linalg.norm(hi-lo,axis=1))<1e-15
  gp=[]
  for xi,eta in [(-1/np.sqrt(3),-1/np.sqrt(3)),(1/np.sqrt(3),-1/np.sqrt(3)),(1/np.sqrt(3),1/np.sqrt(3)),(-1/np.sqrt(3),1/np.sqrt(3))]:gp.append(float(-shape(xi,eta)@d[:,1]))
  native=mn[eid][8:12];assert len(native)==4
  out.append(dict(case=folder.name,eid=eid,time_first=r.time_values[0],time_last=r.time_values[last],first_geometric_penetration_m=-np.mean([u0[b][1]-u0[c][1] for c,b in zip(pair['lower'],pair['upper'])]),last_geometric_penetration_mean_m=float(-d[:,1].mean()),native_ETABLE_PENE_m=a[4],native_GAP_m=a[3],native_status=a[1],native_pressure_Pa=a[2],native_four_point_mean_m=float(native.mean()),native_point_max_m=float(native.max()),geometric_Gauss_max_m=max(gp),point_set_max_residual_m=float(max(abs(np.sort(native)-np.sort(gp)))),mean_residual_m=float(a[4]+a[3]+d[:,1].mean()),initial_clearance_max_m=float(np.max(abs(hi[:,1]-lo[:,1]))),source_rst_sha256=sha(folder/'crack.rst')))
 return out
def main():
 files=json.loads((OLD/'FINAL_MANIFEST.json').read_text())
 for item in files:assert sha(safe(OLD,item['path']))==item['sha256']
 native=json.loads((OLD/'NATIVE_EXECUTION_MANIFEST.json').read_text())
 for item in native:assert sha(safe(OLD,item['path']))==item['sha256']
 env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
 test=subprocess.run([sys.executable,'-m','unittest','test_native','-v'],cwd=OLD,env=env,capture_output=True,text=True);(HERE/'STAGE6_TEST_REPRODUCTION.log').write_text(test.stdout+test.stderr);assert test.returncode==0
 with zipfile.ZipFile(OLD/'REPRODUCIBLE_EVIDENCE_PACKAGE.zip') as z:
  assert z.testzip() is None;names=set(z.namelist());omitted=[a for a in native if a['path'].replace('\\','/') not in names]
 save(HERE/'STAGE6_BASELINE_INTEGRITY.json',dict(sealed_files_checked=len(files),full_native_files_checked=len(native),six_regressions_exit=test.returncode,zip_crc='PASS',excluded_native_files=omitted,zip_scope='Field extraction/input replay; NOT complete native workspace archive. DB needed only for saved-database replay; ESAV/FULL for applicable native restart tasks; all optional for RST field postprocessing.',solver_executable_exists=Path('C:/Program Files/ANSYS Inc/v261/ansys/bin/winx64/ANSYS261.exe').is_file(),POSIX_execution='UNTESTED; portable modules do not import msvcrt'))
 shutil.copy2(OLD/'criteria.json',HERE/'criteria.json')
 save(HERE/'CORRECTION_PLAN.json',dict(recorded_before_native_correction=True,criteria_sha256=sha(HERE/'criteria.json'),absolute_max_m=1.5625e-9,first_change='Only FTOLN .001 factor -> absolute -5e-10 m. FKN=1 preserved. Tighter than scientific limit; not threshold relaxation.',conditional_next='If penetration passes but stiffness warning remains, test force-unit conversion in separate attempt without changing physical model. Do not run sensitivity until conditioning is acceptable.',mesh_study='Keep dimensions/material/load; 3 resolutions with frozen penetration scale1e-4*h and absolute cap1.5625nm; no coarsening for easier tolerance. Not yet executed.'))
 rows=[]
 for folder in sorted((OLD/'HOMOGENEOUS_CONTACT_BENCHMARK').iterdir()):rows+=measure(folder)
 with (HERE/'CONTACT_MEASUREMENT_RECONCILIATION.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 save(HERE/'MEASUREMENT_SUMMARY.json',dict(max_mean_residual_m=max(abs(r['mean_residual_m']) for r in rows),max_point_set_residual_m=max(r['point_set_max_residual_m'] for r in rows),baseline_max_point_penetration_m=max(r['native_point_max_m'] for r in rows),root_cause='Stage6 reader used result0 (time0.1), native ETABLE SET,LAST (time1). Correct result selected without numerical rescaling.',point_reconstruction='Bilinear corresponding reference Gauss positions; undeformed normal+Y and NLGEOM OFF. Small tangential projection differences not asserted identically zero. Native NMISC9..12 retained; sorted point-set comparison does not claim index-order correspondence.'))
 # Build local guarded native runner; Windows locking imported only when called.
 old=(OLD/'run_contact.py').read_text();func=old[old.index('def solve('):old.index('def main():')].replace('def solve(folder):','def solve(folder):\n    import msvcrt')
 (HERE/'native_driver.py').write_text('from common import *\nimport psutil,subprocess,datetime\n'+func)
 print(json.loads((HERE/'MEASUREMENT_SUMMARY.json').read_text()))
if __name__=='__main__':main()
