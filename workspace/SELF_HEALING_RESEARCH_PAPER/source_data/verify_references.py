import json,urllib.request,urllib.parse,concurrent.futures,time
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
QUERIES=['Autonomic healing of polymer composites White Sottos 2001','Microcapsule induced toughening in a self-healing polymer composite Brown Sottos White 2004','In situ poly(urea-formaldehyde) microencapsulation of dicyclopentadiene Brown Kessler Sottos White','Self-healing polymers and composites Blaiszik Kramer Olugebefola Moore Sottos White 2010','Self-healing structural composite materials Kessler Sottos White 2003','Self-healing polymers and composites van der Zwaag review Wu Meure Solomon 2008','Microcapsules and their effects on the fracture toughness of epoxy composites Keller Sottos 2006','Macro- and micro-modeling of crack propagation in encapsulation-based self-healing materials Gilabert Garoz Van Paepegem 2017','A numerical study of the fracture mechanisms of microcapsules Qian Zhou 2013','Simulation of the capillary flow of an autonomic healing agent in discrete cracks in cementitious materials Gardner 2014','The dynamics of capillary flow Washburn 1921','A continuum method for modeling surface tension Brackbill Kothe Zemach 1992','Volume of fluid VOF method for the dynamics of free boundaries Hirt Nichols 1981','A path independent integral and the approximate analysis of strain concentration by notches and cracks Rice 1968','The determination of the elastic field of an ellipsoidal inclusion Eshelby 1957','On the elastic energy of a cracked plate under shear and bending forces Erdogan Sih 1963','Self-healing materials a review of advances in materials chemistry and applications Hager Greil Leyens van der Zwaag Schubert 2010','Microcapsule mechanics and self-healing mechanisms in self-healing materials Mercade-Prieto Allen York Preece Goodwin Zhang 2012']
def fetch(q):
 url='https://api.crossref.org/works?rows=1&query.bibliographic='+urllib.parse.quote(q)
 req=urllib.request.Request(url,headers={'User-Agent':'SHC-ProfessorDraft/1.0 (bibliographic verification)'})
 with urllib.request.urlopen(req,timeout=40) as r: d=json.load(r)['message']['items'][0]
 return {'query':q,'metadata':d,'verification_url':'https://api.crossref.org/works/'+d['DOI']}
if __name__=='__main__':
 dois=['10.1038/35057232','10.1023/B:JMSC.0000016177.73733.dc','10.1080/0265204031000154160','10.1146/annurev-matsci-070909-104532','10.1016/S1359-835X(03)00138-6','10.1016/j.progpolymsci.2008.02.001','10.1016/j.matdes.2017.05.050','10.1016/j.cemconres.2014.01.005','10.1103/PhysRev.17.273','10.1016/0021-9991(92)90240-Y','10.1016/0021-9991(81)90145-5','10.1115/1.3601206','10.1098/rspa.1957.0133','10.1115/1.3656897','10.1002/adma.201003036','10.1038/s41598-019-54242-7','10.3390/app9194098','10.1016/j.apm.2021.08.031']
 records=[]
 for doi in dois:
  target=OUT/'source_data'/('doi_'+str(len(records)+1)+'.json')
  try:
   req=urllib.request.Request('https://doi.org/'+doi,headers={'Accept':'application/vnd.citationstyles.csl+json','User-Agent':'ResearchBibliography/1.0'})
   with urllib.request.urlopen(req,timeout=30) as r:d=json.load(r)
   target.write_text(json.dumps(d,indent=2),encoding='utf8');records.append({'query':doi,'metadata':d,'verification_url':'https://doi.org/'+doi})
   print(len(records),d.get('title'),doi,flush=True)
  except Exception as e:print('FAILED',doi,str(e),flush=True)
  time.sleep(1)
 (OUT/'source_data/crossref_metadata.json').write_text(json.dumps(records,indent=2),encoding='utf8')
 for i,r in enumerate(records,1):
  d=r['metadata'];print(i,d.get('title'),d['DOI'],d.get('container-title'),d.get('published',{}).get('date-parts'))
