from common import *
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
 folder=HERE/'figures';folder.mkdir(exist_ok=True)
 names=['AL_GAUSS','PURE_LM_NODAL','PURE_LM_N8','PURE_LM_N12'];r=[load(HERE/'OPERATOR_RESULTS'/n/'RESULTS.json') for n in names];fig,ax=plt.subplots(figsize=(9,5.4));fig.subplots_adjust(left=.12,right=.98,top=.88,bottom=.25);values=[x['dimensionless_spectral_condition'] for x in r]
 ax.bar(range(4),values,color=['#bb634a','#36798d','#36798d','#36798d']);ax.set_yscale('log');ax.set_xticks(range(4),['Augmented Lagrange\nN4','Pure nodal LM\nN4','Pure nodal LM\nN8','Pure nodal LM\nN12']);ax.set_ylabel('Spectral condition, declared physical coordinates');ax.set_title('Actual exported native reduced tangent systems')
 for i,x in enumerate(values):ax.text(i,x*1.25,f'{x:.4g}',ha='center')
 ax.set_ylim(1e3,1e9);ax.grid(axis='y',alpha=.2);fig.text(.5,.01,'Postprocessing normalization; no change to MAPDL solve or its preconditioner.',ha='center',fontsize=9);fig.savefig(folder/'native_scaled_condition.png',dpi=170);plt.close(fig)
 with (HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.csv').open() as f:rows=list(csv.DictReader(f))
 fig,ax=plt.subplots(figsize=(8.5,6.2));fig.subplots_adjust(left=.12,right=.98,top=.89,bottom=.33)
 for flag,color,label,marker in [('True','#32778a','21 active native multiplier rows','o'),('False','#b85d43','24 omitted rows (5 zero +19 tiny pressure)','x')]:
  a=[r for r in rows if r['native_active_multiplier']==flag];ax.scatter([float(r['x_m'])*1e3 for r in a],[float(r['z_m'])*1e3 for r in a],color=color,label=label,marker=marker,s=50)
 ax.set(xlabel='x [mm]',ylabel='z [mm]',title='Original cylinder: actual retained interface equations');ax.legend(fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.21));ax.set_ylim(-1.2,1.2);ax.grid(alpha=.15);fig.text(.5,.025,'Native omitted-row pressure:0–0.0220104Pa; reference5.45679MPa. Gate6A REJECTED.',ha='center',fontsize=9);fig.savefig(folder/'native_original_constraint_rows.png',dpi=170);plt.close(fig)
 save(HERE/'FIGURE_INDEX.json',[dict(path=p.relative_to(HERE).as_posix(),sha256=sha(p),source='OPERATOR_RESULTS/*/RESULTS.json or ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.csv',synthetic_image=False) for p in folder.glob('*.png')]);print('Two native-data scientific figures generated.')
if __name__=='__main__':main()
