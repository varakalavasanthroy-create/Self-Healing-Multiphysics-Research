"""Re-render preserved real intact-shell ANSYS results, never infer damage."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
ROOT=Path(__file__).resolve().parents[1]
CASE='efff5620-6ca7-4e6a-899a-8c7d7d7391d8'
SOURCE=ROOT/'research/evidence_workflow/v20261108_01/runs'/CASE/'mesh_2'
OUT=ROOT/'simulation_capsule_healing/v20261109_01/mechanical/reused_intact_01'
def run():
    OUT.mkdir(exist_ok=False);record=json.loads((SOURCE/'execution.json').read_text());m=json.loads((SOURCE/'manifest.json').read_text())
    hashes={}
    for name in ['capsule.rst','hydro_stress.csv','deviator_stress.csv','hydro_displacement.csv','deviator_displacement.csv']:
        digest=hashlib.sha256((SOURCE/name).read_bytes()).hexdigest()
        if digest!=record['output_sha256'][name]:raise ValueError('Historical solver output hash mismatch '+name)
        hashes[name]=digest
    hydro=np.genfromtxt(SOURCE/'hydro_stress.csv',delimiter=',',names=True);dev=np.genfromtxt(SOURCE/'deviator_stress.csv',delimiter=',',names=True)
    if not np.array_equal(hydro['element'],dev['element']):raise ValueError('Load-case element mismatch')
    fields={k:hydro[k]+dev[k] for k in ['sxx_Pa','syy_Pa','szz_Pa','sxy_Pa']}
    x,y,z,xy=[fields[k] for k in ['sxx_Pa','syy_Pa','szz_Pa','sxy_Pa']];vm=np.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*xy**2)/1e6
    polys=[];materials=[]
    for e in m['elements']:
        n=e['nodes'];polys.append(np.array([m['nodes'][str(n[k])] for k in [0,4,1,5,2,6,3,7]])*1e6);materials.append(e['material'])
    if len(polys)!=len(vm):raise ValueError('Mesh/result count mismatch')
    fig,axes=plt.subplots(1,3,figsize=(18,6),dpi=160)
    for ax in axes:ax.set(aspect='equal',xlim=(0,30),ylim=(0,30),xlabel='Radial coordinate [µm]',ylabel='Axial coordinate [µm]')
    colours=['#397cc1' if k==2 else '#bbbfc3' for k in materials]
    axes[0].add_collection(PolyCollection(polys,facecolors=colours,edgecolors='none'));axes[0].set_title('Intact PMMA-like shell / epoxy-like matrix\nCore is pressure-only volume closure')
    axes[1].add_collection(PolyCollection(polys,facecolors=colours,edgecolors='#263645',linewidths=.25));axes[1].set_title('Actual axisymmetric element connectivity\nNo explicit crack or rupture opening')
    c=PolyCollection(polys,array=vm,cmap='viridis',edgecolors='none');axes[2].add_collection(c);fig.colorbar(c,ax=axes[2],label='Element-mean von Mises stress [MPa]');axes[2].set_title('Actual hydro + deviator load-case stresses\nLinear elastic superposition')
    fig.suptitle('ANSYS preserved intact-cell result · NOT crack propagation or capsule rupture',fontsize=17)
    fig.text(.04,.025,'Conditional uncalibrated material inputs · core tensile-pressure/cavitation validity unresolved · no computed damage, healing or mechanical recovery',fontsize=11,color='#9b3a17')
    fig.tight_layout(rect=(0,.06,1,.92));fig.savefig(OUT/'intact_geometry_mesh_stress.png');plt.close(fig)
    result={'execution_id':'capsule_healing_20261109_01','date':'2026-11-09','original_case_id':CASE,'original_finished_utc':record['finished_utc'],'software':'ANSYS native MAPDL261; preserved actual outputs','classification':'EXECUTED_HISTORICAL_INTACT_ELASTIC_REPLOTTED','source_folder':str(SOURCE),'verified_output_sha256':hashes,'new_solver_execution':False,'fracture':'BLOCKED','rupture_numerically':False,'physical_validation':'NOT_ESTABLISHED','limitations':['Core negative pressure; cavitation data missing','Perfectly bonded intact elastic axisymmetric cell','No calibrated matrix/interface/shell fracture law','No compatible healed-region properties']}
    (OUT/'reuse_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':run()
