import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import *
from field_analysis import fields,grid_sample
def main():
 out=HERE/'figures';out.mkdir(exist_ok=False);fs=fields();plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
 fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained')
 z=np.linspace(-.001,.001,1001);x=np.full_like(z,-.000483)
 for F,name in zip(fs,['coarse','middle','fine','edge graded']):ax[0,0].plot(z*1e3,F.value(x,z)/1e6,label=name)
 ax[0,0].set(xlabel='z (mm)',ylabel='Pressure (MPa)',title='Physically matched axial trace at x = -0.483 mm');ax[0,0].legend()
 F=fs[2];x=np.linspace(-.001,0,1001);z=np.full_like(x,.000037)
 ax[0,1].plot(x*1e3,F.value(x,z)/1e6,label='Native Gauss bilinear trace',lw=2)
 ax[0,1].plot(x*1e3,F.value(x,z,'projection')/1e6,'--',label='Independent trace operator')
 ax[0,1].plot(x*1e3,F.value(x,z,'solid_stress')/1e6,':',label='Mapped native solid stress')
 ax[0,1].axhline(F.data['reference_pressure_Pa']/1e6,c='black',lw=.7,label='Affine elastic reference')
 ax[0,1].set(xlabel='x (mm)',ylabel='Pressure (MPa)',title='Fine mesh: contact representation versus solid traction');ax[0,1].legend(fontsize=8)
 q=load(HERE/'PROJECTION_DIAGNOSTICS.json');ax[1,0].bar(['coarse','middle','fine','graded'],[a['native_pressure_vs_projection_relative_area_L2']*100 for a in q]);ax[1,0].set(ylabel='Area L2 discrepancy (%)',title='Independent operator predicts actual native Gauss fields')
 import csv,io
 seq=list(csv.DictReader(io.StringIO((HERE/'REDUCED_PROJECTION_REFINEMENT.csv').read_text())));n=[int(r['axial_cells_coarse']) for r in seq]
 ax[1,1].semilogx(n,[float(r['exact_whole_patch_mesh_difference_relative_Linf'])*100 for r in seq],'o-',label='Whole-patch essential maximum')
 ax[1,1].semilogx(n,[float(r['sampled161_relative_Linf'])*100 for r in seq],'o-',label='Fixed161 point-grid maximum');ax[1,1].axhline(5,color='red',ls='--',label='Original5% limit')
 ax[1,1].set(xlabel='Axial cells in derived coarse projection',ylabel='Mesh-difference Linf (%)',title='Reduced model only: fixed sampling can miss edge layers');ax[1,1].legend(fontsize=8)
 fig.suptitle('Stage6C3 saved-field diagnosis. No new native solve; original Gate6A remains REJECTED.',fontsize=13)
 fig.savefig(out/'pressure_traces_and_sampling.png',dpi=170);plt.close(fig)
 fig,ax=plt.subplots(1,3,figsize=(12,4.3),layout='constrained');x,z,p=grid_sample(F,201,'bilinear');_,_,q=grid_sample(F,201,'projection');_,_,s=grid_sample(F,201,'solid_stress')
 for a,field,title,label in zip(ax,[p/1e6,(p-q)/1e3,(p-s)/1e6],['Native Gauss bilinear field','Native minus independent projection','Contact trace minus native solid traction'],['MPa','kPa','MPa']):
  im=a.pcolormesh(x*1e3,z*1e3,field,shading='nearest',cmap='coolwarm' if 'minus' in title else 'viridis');fig.colorbar(im,ax=a,label=label);a.set(xlabel='x (mm)',ylabel='z (mm)',title=title)
 fig.suptitle('Actual fine-mesh fields and labelled derived mappings on full reference contact plane')
 fig.savefig(out/'fine_field_operator_residual.png',dpi=170);plt.close(fig)
 save(HERE/'FIGURE_INDEX.json',[dict(path=p.relative_to(HERE).as_posix(),sha256=sha(p),source='NATIVE_EXPORT_MANIFEST.json; PROJECTION_DIAGNOSTICS.json; REDUCED_PROJECTION_REFINEMENT.csv',provenance='Scientific postprocessing/reduced mathematical calculations, not experimental data') for p in sorted(out.glob('*.png'))])
 print('Two scientific figures generated from saved fields and labelled derived sequence')
if __name__=='__main__':main()
