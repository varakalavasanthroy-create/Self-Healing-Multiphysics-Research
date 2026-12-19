"""Scientific figures from saved raw fields; not images synthesized by an LLM."""
from common import *
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
 folder=HERE/'figures';folder.mkdir(exist_ok=False)
 names=['AL_GAUSS','AL_PROJECTED','NORMAL_LM_DUAL','PURE_LM_NODAL'];fig,ax=plt.subplots(figsize=(10,4.8),layout='constrained')
 for j,n in enumerate(names):
  d=load(HERE/'NATIVE_CONTACT_ATTEMPTS'/n/'ANALYSIS_V2/NATIVE_FIELDS.json');p=np.array([v for f in d['faces'] for v in f['native_raw_pressure_Pa']])/1e6
  ax.scatter(np.linspace(j-.12,j+.12,len(p)),p,s=8,label=n.replace('_',' '))
 ax.axhline(1,color='k',linestyle='--',linewidth=1,label='Undeformed analytical reference')
 ax.set_xticks(range(4),['Aug. Lagrange\nGauss','Aug. Lagrange\nstandard projection','Normal Lagrange\ndual projection','Pure Lagrange\nnodal']);ax.set_ylabel('Native reported pressure [MPa]');ax.set_title('Separate constant-pressure patch: all raw pressure records')
 ax.set_ylim(.9997,1.00008);ax.grid(axis='y',alpha=.25);ax.text(.02,.06,'No native pressure smoothing; projected area convention retained.\nThis patch does not admit the original cracked cylinder.',transform=ax.transAxes,fontsize=9)
 fig.savefig(folder/'coarse_patch_native_pressure.png',dpi=180);plt.close(fig)
 # One original native result, exported read-only for a portable plotting fixture.
 from ansys.mapdl import reader
 src=HERE/'NATIVE_CONTACT_ATTEMPTS/ORIGINAL_CYLINDER_PURE_LM';r=reader.read_binary(src/'patch.rst');xyz={int(n):v for n,v in zip(r.mesh.nnum,r.mesh.nodes)};d=load(src/'ORIGINAL_DIAGNOSTIC_RESULT.json');rows=[]
 for f in d['native_fields']:
  for node,p in zip(f['lower'],f['native_pressure_Pa']):rows.append(dict(element=f['element'],node=node,x_m=float(xyz[node][0]),z_m=float(xyz[node][2]),pressure_Pa=p,reference_pressure_Pa=d['conditional_affine_reference_Pa'],source_RST_sha256=sha(src/'patch.rst')))
 csvout(HERE/'ORIGINAL_NATIVE_PRESSURE_POINTS.csv',rows)
 fig,axs=plt.subplots(1,2,figsize=(10.8,4.5),layout='constrained')
 scatter=axs[0].scatter([r['x_m']*1e3 for r in rows],[r['z_m']*1e3 for r in rows],c=[r['pressure_Pa']/r['reference_pressure_Pa'] for r in rows],cmap='viridis',vmin=0,vmax=1,s=35);fig.colorbar(scatter,ax=axs[0],label='Native nodal p / conditional affine p*')
 axs[0].set(xlabel='x [mm]',ylabel='z [mm]',title='Unchanged cylinder: zero edge pressure\nNative reported nodes, no averaging')
 x=[2,3,4];l=load(HERE/'FRACTIONAL_MULTIPLIER_STABILITY.json');axs[1].plot(x,[v['H1_L2_pressure_beta'] for v in l],'o-',label='H1 / L2 multiplier diagnostic');axs[1].plot(x,[v['H1_spectral_Hminus_half_beta'] for v in l],'s-',label='H1 / spectral H^-1/2 diagnostic');axs[1].set(xlabel='Independent operator cells per edge',ylabel='Dimensionless finite-mesh indicator',title='Independent norms: finite evidence only');axs[1].legend(fontsize=8);axs[1].grid(alpha=.25)
 fig.suptitle('Original Gate 6A remains REJECTED; no capsule qualification',fontsize=12);fig.savefig(folder/'original_constraint_and_norm_diagnostics.png',dpi=180);plt.close(fig)
 save(HERE/'FIGURE_INDEX.json',[dict(path=p.relative_to(HERE).as_posix(),sha256=sha(p),source='Unsmoothed native exports / ORIGINAL_NATIVE_PRESSURE_POINTS.csv / FRACTIONAL_MULTIPLIER_STABILITY.json',experimental_validation=False) for p in folder.glob('*.png')])
 print('Two source-bound scientific figures generated.')
if __name__=='__main__':main()
