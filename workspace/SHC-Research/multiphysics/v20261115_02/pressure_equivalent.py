"""Solid-only pressure-equivalent reanalysis for CINT; never omit cavity force.
Admit SIFs only if displacement equivalence and contour checks pass.
"""
import json,sys
from pathlib import Path
import numpy as np
from campaign import HERE,save,sha,solve
def run(source):
 source=Path(source);inp=json.loads((source/'input.json').read_text());lev=inp['level'];p=float(np.loadtxt(source/'pressure.csv'));m=np.load(HERE/'meshes'/f'L{lev}'/'mesh.npz')
 folder=source.parent/(source.name+'_pressure_equivalent');folder.mkdir(exist_ok=False)
 lines=(source/'model.inp').read_text().splitlines();start=lines.index('ESEL,S,MAT,,2');end=lines.index('ALLSEL,ALL',start);lines[start:end+1]=[]
 lines=[s for s in lines if not s.startswith(('ET,2,','TB,FLUID','TBDATA,1,','N,'+str(inp['pressure_node'])+','))]
 j=lines.index('*CFOPEN,pressure,csv');end=lines.index('*CFCLOS',j);lines[j:end+1]=[]
 keys={tuple(sorted(f)):False for f in m['cavity_faces'][:,:3]};loads=[]
 for e,t in enumerate(m['tet'][:,:4]):
  for face,loc in enumerate([(0,1,2),(0,1,3),(1,2,3),(2,0,3)],1):
   key=tuple(sorted(t[list(loc)]))
   if key in keys:loads.append(f'SFE,{e+1},{face},PRES,,{p:.16e}');keys[key]=True
 assert all(keys.values())
 j=lines.index('NSUBST,1');ct=inp['front_query_node']
 cint=['CINT,NEW,1','CINT,TYPE,SIFS','CINT,CTNC,FRONT','CINT,NORM,0,2','CINT,NCON,4','CINT,UMM,ON','CINT,NEW,2','CINT,TYPE,JINT','CINT,CTNC,FRONT','CINT,NORM,0,2','CINT,NCON,4','CINT,UMM,ON']
 lines[j:j]=loads+cint
 j=lines.index('SAVE');post=['*CFOPEN,fracture,csv','*VWRITE',"('contour,KI,KII,KIII,J')"]
 for k in range(1,5):
  for var,typ,obj in [('v1','K1',1),('v2','K2',1),('v3','K3',1),('v4','JINT',2)]:post.append(f'*GET,{var},CINT,{obj},CTIP,{ct},CONTOUR,{k},DTYPE,{typ}')
  post +=[f'*VWRITE,{k},v1,v2,v3,v4',"(F12.0,4(',',E24.16))"]
 post+=['*CFCLOS'];lines[j:j]=post
 (folder/'model.inp').write_text('\n'.join(lines)+'\n');save(folder/'input.json',{**inp,'pressure_equivalent_source':str(source.relative_to(HERE)),'source_pressure_Pa':p,'source_rst_sha256':sha(source/'model.rst'),'loaded_cavity_faces':len(loads),'deck_sha256':sha(folder/'model.inp')})
 solve(folder)
 if json.loads((folder/'execution.json').read_text())['status']!='SOLVED_NOT_VERIFIED':return
 a=np.loadtxt(source/'displacement.csv',delimiter=',',skiprows=1);b=np.loadtxt(folder/'displacement.csv',delimiter=',',skiprows=1)
 error=float(np.linalg.norm(a[:len(b),1:]-b[:,1:])/np.linalg.norm(a[:len(b),1:]))
 fr=np.loadtxt(folder/'fracture.csv',delimiter=',',skiprows=1)
 save(folder/'equivalence.json',{'displacement_relative_L2':error,'raw_contours':fr.tolist(),'equivalence_pass':error<1e-4,'SIF_admission':'PENDING contour/material-domain and mesh convergence; equivalence alone insufficient'})
if __name__=='__main__':run(sys.argv[1])
