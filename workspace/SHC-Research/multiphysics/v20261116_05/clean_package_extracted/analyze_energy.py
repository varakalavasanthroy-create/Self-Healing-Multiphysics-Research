import json,csv
import numpy as np
from ansys.mapdl import reader
from common import HERE,save,sha
from postprocess import run_case
def main():
    results={};records=[]
    for folder in sorted((HERE/'energy_native').iterdir()):
        state=json.loads((folder/'execution.json').read_text());assert state['exit_code']==0 and state['errors']==0
        for name,digest in state['hashes'].items():assert sha(folder/name)==digest
        r=reader.read_binary(folder/'crack.rst');e,eng,_=r.element_solution_data(0,'ENG');engmap={int(n):v for n,v in zip(e,eng)}
        raw=np.loadtxt(folder/'native_energy.csv',delimiter=',',skiprows=1)
        err=max(abs(float(row[1])-engmap[int(row[0])][1])/max(abs(float(row[1])),1e-30) for row in raw)
        uids,u=r.nodal_solution(0);umap={int(n):v for n,v in zip(uids,u)};rf,rfn,rfd=r.nodal_reaction_forces(0)
        U=sum(float(row[1]) for row in raw);work=.5*sum(float(f)*umap[int(n)][int(d)-1] for f,n,d in zip(rf,rfn,rfd))
        volume=sum(float(row[2]) for row in raw)
        rec=dict(case=folder.name,U_J=U,half_reaction_work_J=work,half_work_relative_error=abs(work/U-1),ENG_vs_native_ETABLE_max_relative_error=err,volume_m3=volume,shift_m=json.loads((folder/'perturbation.json').read_text())['shift_m'])
        records.append(rec);results[folder.name]=rec
    assert len(results)==11
    save(HERE/'ENERGY_NATIVE_RESULTS.json',records)
    rows=[]
    for level in range(3):
        folder=HERE/'energy_native'/f'L{level}_shiftp0d0um'
        rows.extend(run_case(folder,HERE/'energy_independent'/folder.name,folder.name))
    with (HERE/'ENERGY_BASELINE_J.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    checks=[]
    for L in range(3):
        minus=results[f'L{L}_shiftm2d0um'];plus=results[f'L{L}_shiftp2d0um'];G=-(plus['U_J']-minus['U_J'])/(4e-6*4e-5)
        values=[float(r['J_N_m']) for r in rows if r['case']==f'L{L}_shiftp0d0um' and r['order']==4]
        checks.append(dict(level=L,energy_release_G_N_m=G,independent_J_mean_N_m=float(np.mean(values)),G_vs_J_error=abs(G/np.mean(values)-1)))
    half=-(results['L2_shiftp1d0um']['U_J']-results['L2_shiftm1d0um']['U_J'])/(2e-6*4e-5)
    checks[-1].update(half_step_G_N_m=half,half_step_change=abs(half/checks[-1]['energy_release_G_N_m']-1),fine_middle_G_change=abs(checks[-1]['energy_release_G_N_m']/checks[-2]['energy_release_G_N_m']-1))
    save(HERE/'ENERGY_RELEASE_CHECK.json',dict(controls='DISPLACEMENT; Pi=U because no applied-force work. Reactions do not enter prescribed-displacement Pi. Half reaction work=U is a separate linear equilibrium identity.',checks=checks))
    print(checks)
if __name__=='__main__':main()
