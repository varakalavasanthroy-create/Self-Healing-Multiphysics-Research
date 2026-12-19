"""Scientific plots from actual native samples and derived registered fields."""
import json,csv,io
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import *
from forensic import sample

def main():
    out=HERE/'PRESSURE_ERROR_MAPS';out.mkdir(exist_ok=True)
    faces=[json.loads((HERE/'PACKAGED_SOURCES'/(n+'_fields.json')).read_text())['faces'] for n in ['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1']]
    new=json.loads((HERE/'TARGETED_FIELD_DATA.json').read_text())['faces'];surfaces=faces+[new]
    grids=[]
    for f in surfaces:x,z,p=sample(f,161,[-.001,0,-.001,.001]);grids.append(p/1e6)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axs=plt.subplots(2,3,figsize=(12,7),layout='constrained')
    for ax,p,title in zip(axs[0],grids[1:],['Uniform middle','Uniform fine','One axial-edge graded trial']):
        im=ax.pcolormesh(x*1e3,z*1e3,p,shading='nearest',cmap='viridis',vmin=0,vmax=max(g.max() for g in grids));ax.set_title(title);fig.colorbar(im,ax=ax,label='Mapped pressure (MPa)')
    diffs=[grids[0]-grids[1],grids[1]-grids[2],grids[2]-grids[3]];v=max(abs(d).max() for d in diffs)
    for ax,d,title in zip(axs[1],diffs,['Coarse minus middle','Middle minus fine','Uniform fine minus graded']):
        im=ax.pcolormesh(x*1e3,z*1e3,d,shading='nearest',cmap='coolwarm',vmin=-v,vmax=v);ax.set_title(title);fig.colorbar(im,ax=ax,label='Pressure difference (MPa)')
    for ax in axs.flat:ax.set_xlabel('x (mm)');ax.set_ylabel('z (mm)')
    fig.suptitle('Full contact patch retained; Gauss-sample bilinear reconstruction, final time 1\nInterpolated diagnostic fields. Spatial convergence remains REJECTED.',fontsize=12)
    fig.savefig(out/'full_patch_pressure_and_error.png',dpi=170);plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
    for label,p in zip(['coarse','middle','fine','graded'],grids):
        axs[0].plot(z[:,80]*1e3,p[:,80],label=label)
    axs[0].set(xlabel='z (mm)',ylabel='Mapped pressure (MPa)',title='Fixed x near -0.5 mm; no edge masking');axs[0].legend()
    for j,label in enumerate(['coarse','middle','fine']):
        data=json.loads((HERE/'PACKAGED_SOURCES'/(['compression_s1_fkn1','compression_s2_fkn1','compression_s3_fkn1'][j]+'_fields.json')).read_text())['points'];dz=.002/[4,8,12][j]
        zz=np.array([p['reference_z_m'] for p in data]);pp=np.array([p['pressure_Pa'] for p in data]);unique=np.unique(zz);peak=np.array([pp[zz==v].max() for v in unique]);keep=unique>=0
        axs[1].plot((.001-unique[keep])/dz,peak[keep]/1e6,'o-',label=label)
    axs[1].set(xlabel='Distance from end / local axial cell size',ylabel='Maximum native sample pressure (MPa)',title='Native sample maxima track cell locations');axs[1].legend()
    fig.suptitle('Boundary-layer evidence is numerical; a physical singularity is not established')
    fig.savefig(out/'contact_edge_profiles.png',dpi=170);plt.close(fig)
    data=list(csv.DictReader(io.StringIO((HERE/'MESH_QUALITY_AND_PRESSURE_ERROR_CORRELATION.csv').read_text())));summary=[]
    fig,ax=plt.subplots(figsize=(7.4,4.8),layout='constrained')
    for name in ['compression_s2_fkn1','compression_s3_fkn1']:
        rows=[r for r in data if r['case']==name];c=np.array([float(r['deformed_jac_condition']) for r in rows]);e=np.array([float(r['local_native_sample_difference_RMS_Pa']) for r in rows]);summary.append(dict(case=name,pearson_jac_condition_vs_pressure_difference=float(np.corrcoef(c,e)[0,1]),contact_faces=len(rows),provenance='DERIVED correlation, not causation'))
        ax.scatter(c,e/1e6,s=12,alpha=.5,label=name)
    ax.set(xlabel='Underlying-solid deformed Jacobian condition proxy',ylabel='Coordinate-matched pressure RMS difference (MPa)',title='Contact-face quality and pressure difference');ax.legend()
    fig.savefig(out/'quality_pressure_correlation.png',dpi=170);plt.close(fig);save(HERE/'QUALITY_CORRELATION_SUMMARY.json',summary)
    save(HERE/'FIGURE_INDEX.json',[dict(path=p.relative_to(HERE).as_posix(),sha256=sha(p),provenance='DERIVED_FROM_NATIVE_FIELDS_NOT_EXPERIMENTAL') for p in sorted(out.glob('*.png'))])
    print('Created 3 scientific figures',summary)
if __name__=='__main__':main()
