from pathlib import Path
import json,csv,hashlib,math,urllib.request
import numpy as np
O=Path(__file__).resolve().parent;R=O.parents[1];W=R/'SHC-Research';B=W/'reports/paper_draft/v20261116_01'
rows=list(csv.DictReader((B/'RESULT_EVIDENCE_LEDGER.csv').open(encoding='utf-8-sig')))
checked=[]
for row in rows:
 p=Path(row['path']);actual=hashlib.sha256(p.read_bytes()).hexdigest();checked.append({'path':str(p),'sha256':actual,'matches_pinned':actual==row['sha256']})
assert all(x['matches_pinned'] for x in checked)
source=W/'research/advanced_multiphysics/v20261109_01/matlab_after/shell_comparison/mesh_2_matched_comparison.csv'
field=list(csv.DictReader(source.open()));pole=field[0]
T=np.array([[float(pole['analytic_sxx_Pa']),0,float(pole['analytic_sxz_Pa'])],[0,float(pole['analytic_syy_Pa']),0],[float(pole['analytic_sxz_Pa']),0,float(pole['analytic_szz_Pa'])]])
metrics={'analytical_pole_principal_MPa':float(np.linalg.eigvalsh(T)[-1]/1e6),'pole_theta_deg':math.degrees(math.atan2(float(pole['x_m']),float(pole['z_m']))),'source':str(source),'d_m':.0002014,'KI_Pa_sqrt_m':421300,'p_MPa':421300/math.sqrt(2*math.pi*.0002014)/1e6}
c=list(csv.DictReader((R/'SELF_HEALING_RESEARCH_PAPER/tables/matlab_mesh_convergence.csv').open()));metrics['PDE_finest_MPa']=float(c[-1]['peakShellStress'])/1e6;metrics['peak_difference_percent']=100*abs(metrics['analytical_pole_principal_MPa']-metrics['PDE_finest_MPa'])/metrics['analytical_pole_principal_MPa']
metrics['legacy_centroid_volume_m3']=2.0643822063e-15;metrics['clipped_volume_m3']=1.9865741287e-15;metrics['clipping_reduction_percent']=100*(1-metrics['clipped_volume_m3']/metrics['legacy_centroid_volume_m3']);metrics['clipped_equivalent_um']=metrics['clipped_volume_m3']/(10e-6*117.6e-6)*1e6
metrics['same_mesh_dt_difference_percent']=100*(1.5259921493861714e-17/1.5237003591105127e-17-1)
(O/'source_verification.json').write_text(json.dumps({'pinned_source_checks':checked,'recomputed_metrics':metrics},indent=2),encoding='utf8')
refs=json.loads((R/'SELF_HEALING_RESEARCH_PAPER/source_data/crossref_metadata.json').read_text(encoding='utf8'))
for doi in ['10.1021/acs.langmuir.0c00399','10.3390/coatings15060727','10.1021/acsomega.5c09864']:
 req=urllib.request.Request('https://doi.org/'+doi,headers={'Accept':'application/vnd.citationstyles.csl+json'})
 with urllib.request.urlopen(req,timeout=40) as response:data=json.load(response)
 assert data['DOI'].lower()==doi.lower()
 refs.append({'metadata':data,'verification_url':'https://doi.org/'+doi})
(O/'references_metadata.json').write_text(json.dumps(refs,indent=2),encoding='utf8')
print('Pinned sources:',len(checked),'all unchanged. Eigenvalue:',metrics['analytical_pole_principal_MPa'],'MPa; theta:',metrics['pole_theta_deg'],'degrees. References:',len(refs))
