import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from campaign import HERE
def main():
 out=HERE/'figures';out.mkdir(exist_ok=True)
 folder=HERE/'runs/G01_C01_M1/L0_A03'
 if not (folder/'actual_aperture.npz').exists():folder=HERE/'runs/G01_C01_M1/L0_A02'
 bulk=json.loads((folder/'input.json').read_text()).get('core_bulk_Pa',2e9)
 m=np.load(HERE/'meshes/L0/mesh.npz');X=m['xyz'];t=m['tet'].astype(int)-1
 s=np.loadtxt(folder/'stress_energy.csv',delimiter=',',skiprows=1);centers=X[t[:,:4]].mean(axis=1);cut=abs(centers[:,2])<5e-6
 aperture=np.load(folder/'actual_aperture.npz');v=aperture['upper_m']-aperture['lower_m'];lo=aperture['lower_m'].mean(axis=1)
 fig,ax=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
 p=ax[0].scatter(centers[cut,0]*1e6,centers[cut,1]*1e6,c=s[cut,1]/1e6,s=3,cmap='viridis');fig.colorbar(p,ax=ax[0],label='Element principal stress [MPa]')
 ax[0].plot([-156.28,-96],[0,0],'r-',lw=2,label='Fixed crack ends at −96 µm')
 for radius in [90,88.2]:ax[0].add_patch(plt.Circle((0,0),radius,fill=False,color='black',lw=.8))
 ax[0].set(xlabel='x [µm]',ylabel='y [µm]',title='Native MAPDL Mode I: near-midplane elements',aspect='equal');ax[0].legend(fontsize=7)
 p=ax[1].scatter(lo[:,0]*1e6,lo[:,2]*1e6,c=v[:,:,1].mean(axis=1)*1e9,s=8,cmap='magma');fig.colorbar(p,ax=ax[1],label='Paired-face opening [nm]')
 ax[1].set(xlabel='x [µm]',ylabel='z [µm]',aspect='equal');ax[1].set_title('Computed crack opening\n(intact capsule)',fontsize=10)
 fig.suptitle(f'G01_C01_M1 / L0 / Kcore={bulk/1e9:g}GPa — conditional elasticity, not physically validated',fontsize=10)
 fig.savefig(out/'actual_mode_I_stress_aperture.png',dpi=160);plt.close(fig)
 metrics=[json.loads(p.read_text()) for p in sorted((HERE/'runs').glob('G01_C01_M*/L0_A*/metrics.json')) if json.loads((p.parent/'input.json').read_text()).get('core_bulk_Pa',2e9)==2e9]
 fig,ax=plt.subplots(figsize=(7,4),layout='constrained');positions=np.arange(len(metrics));a=[r['MATLAB_linear_FE_energy_J']*1e12 for r in metrics];b=[r['strain_energy_solid_plus_core_J']*1e12 for r in metrics]
 ax.bar(positions-.17,a,.34,label='Independent MATLAB linear tetra');ax.bar(positions+.17,b,.34,label='MAPDL quadratic tetra + fluid')
 ax.set_xticks(positions,[r['case_id'] for r in metrics]);ax.set(ylabel='Strain energy [pJ]',title='Actual 2 GPa variant: differing FE order; not experimental data')
 ax.legend(fontsize=8);fig.savefig(out/'independent_energy_comparison.png',dpi=160);plt.close(fig)
 refined=[json.loads(p.read_text()) for p in sorted((HERE/'condensed_results').glob('*/metrics.json'))]
 if len(refined)==3:
  counts=[json.loads((HERE/'meshes'/f"L{r['level']}"/'audit.json').read_text())['elements'] for r in refined]
  fig,axes=plt.subplots(1,3,figsize=(11,3.5),layout='constrained')
  for ax,key,scale,label in zip(axes,['energy_J','COD_max_m','shell_centroid_principal_max_Pa'],[1e12,1e9,1e-6],['Energy [pJ]','Max opening [nm]','Max centroid shell stress [MPa]']):
   ax.plot(counts,[r[key]*scale for r in refined],'o-');ax.set(xlabel='Quadratic tetrahedra',ylabel=label);ax.ticklabel_format(axis='x',style='sci',scilimits=(0,0));ax.grid(alpha=.2)
  fig.suptitle('Three native-basis mesh levels + pressure closure; Kcore1.5GPa. Fracture/experimental gates remain open.',fontsize=9)
  fig.savefig(out/'mode_I_three_level_refinement.png',dpi=170);plt.close(fig)
if __name__=='__main__':main()
