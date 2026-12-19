"""Traceable literature extraction and independent arithmetic checks; no target fitting."""
from pathlib import Path
import csv, json, math, hashlib, urllib.request, datetime, platform
from pypdf import PdfReader
R=Path(__file__).resolve().parent
def main():
 meta=json.load(urllib.request.urlopen('https://api.figshare.com/v2/articles/28945549',timeout=30))
 (R/'supplement_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
 f=meta['files'][0]
 data=urllib.request.urlopen(f['download_url'],timeout=40).read()
 assert data.startswith(b'%PDF') and hashlib.md5(data).hexdigest()==f['computed_md5']
 (R/'romp_multistep_SI.pdf').write_bytes(data)
 (R/'romp_multistep_SI.pdf.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+(p.extract_text() or '') for i,p in enumerate(PdfReader(R/'romp_multistep_SI.pdf').pages)),encoding='utf-8')
 rows=[]
 def add(source,locator,parameter,value,unit,condition,quality='PUBLISHED',restriction='Component benchmark only; target calibration OPEN'):
  rows.append(dict(source=source,locator=locator,parameter=parameter,value=value,unit=unit,condition=condition,status=quality,target_restriction=restriction))
 for beta,H,t1,t2,t3 in [(5,141.93,53.73,86.65,113.48),(10,146.33,59.66,96.79,117.57),(15,148.54,65.61,105.25,127.01)]:
  for par,val,u in [('heating_rate',beta,'degC/min'),('reaction_enthalpy',H,'J/g'),('peak_1',t1,'degC'),('peak_2',t2,'degC'),('peak_3',t3,'degC')]:
   add('10.1021/acsapm.5c00740','p6252 Table2; PDFpage3 visually checked',par,val,u,f'beta={beta} degC/min; G1 approx9.12 mass%; contact-limited DSC')
 for i,(E,A,m,n,c) in enumerate([(56452,19.9,.04,1.15,1.33),(79814,26.3,.4,.9,.33),(130114,40.2,.05,1.6,.28)],1):
  for par,val,u in [('activation_energy',E,'J/mol'),('printed_preexponential',A,'s^-1 (printed; unresolved)'),('reaction_order_m',m,'1'),('reaction_order_n',n,'1'),('contribution_coefficient',c,'1')]:
   add('10.1021/acsapm.5c00740','p6255 Table3; PDFpage6 visually checked',par,val,u,f'process{i}; AUTHOR FIT, not independent measurements','PUBLISHED_FIT','BLOCKED for direct rate reuse pending prefactor/normalization audit')
 for par,val,u,cond,loc in [
  ('gel_time',19.7,'min','55degC; G2 .04wt%; 1rad/s','Figure1 caption'),
  ('gel_time',50,'min','40degC; G2 .12wt%; approximate prose','Figure3 discussion'),
  ('gel_time',5,'min','60degC; G2 .12wt%; approximate prose','Figure3 discussion'),
  ('gel_time',70,'min','50degC; G2 .04wt%; approximate prose','Figure3 discussion'),
  ('gel_time',10,'min','50degC; G2 .12wt%; approximate prose','Figure3 discussion'),
  ('activation_energy',79.3,'kJ/mol','reported +/-1.0; uncertainty definition not established','Figure4 discussion'),
  ('initial_viscosity',1.0,'mPa.s','20degC; stated materials property; not demonstrated rheometry result','Materials')]:
  add('10.1021/acsomega.5c09864',loc+'; EuropePMC fullTextXML',par,val,u,cond)
 add('10.3390/coatings15060727','p3 section2.1; visually checked','core_DMF_fraction',90,'vol%','DMF:DCPD=90:10; PMMA fiber; G1 in shell5wt%','PUBLISHED','Morphology/chemistry precedent only; not neat DCPD spherical capsules')
 for rpm,mean,sd,N in [('2000-1',174.52,43.16,152),('2000-2',170.75,34.9,143),('2500',137.47,32,101),('3000',130.06,29.28,180)]:
  add('10.3390/ma16145191','Table1; XML materials-16-05191-t001','capsule_diameter',mean,'nm (as printed)',f'UF/DCPD; rpm={rpm}; SD={sd}; approximateN={N}','PUBLISHED_UNIT_QUERY','Do not convert silently to micrometres; resolve scale using original microscopy')
 with (R/'NUMERICAL_EXTRACTION.csv').open('w',newline='',encoding='utf-8') as out:
  w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 # Independently compute SI conversions and diagnostics, never change source values.
 diagnostics={'gel_19_7min_s':19.7*60,'viscosity_1mPas_Pas':.001,
 'approx_two_point_Ea_Jmol':8.314462618*math.log(50/5)/(1/313.15-1/333.15),
 'sum_published_contributions':1.33+.33+.28,
 'literal_first_process_k_333K_s-1':19.9*math.exp(-56452/(8.314462618*333.15)),
 'table2_SI':[{'heating_K_s':b/60,'enthalpy_J_kg':h*1000} for b,h in [(5,141.93),(10,146.33),(15,148.54)]],
 'interpretation':'Two-point Ea is a consistency diagnostic from approximate values, NOT a calibrated parameter or independent validation. Literal prefactor calculation highlights ambiguity; no ln(A) correction assumed.'}
 (R/'INDEPENDENT_CHECKS.json').write_text(json.dumps(diagnostics,indent=2),encoding='utf-8')
 assert diagnostics['gel_19_7min_s']==1182
 assert abs(diagnostics['sum_published_contributions']-1.94)<1e-12
 assert len(rows)==42
 manifest=[]
 for p in sorted(R.iterdir()):
  if p.is_file() and p.name!='FILE_MANIFEST.json':manifest.append({'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 (R/'FILE_MANIFEST.json').write_text(json.dumps({'execution_id':'lit_20261107_01','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),'files':manifest,'checks_passed':3,'target_calibration':'OPEN','independent_experimental_validation':'NOT_COMPLETED'},indent=2),encoding='utf-8')
 print(json.dumps({'extracted_rows':len(rows),'diagnostics':diagnostics},indent=2))
if __name__=='__main__': main()
