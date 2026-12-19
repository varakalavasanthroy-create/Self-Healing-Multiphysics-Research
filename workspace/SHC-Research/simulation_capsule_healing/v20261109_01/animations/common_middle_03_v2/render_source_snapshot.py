"""Render native cell data only. No invented/interpolated simulation frames."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
from shc.healing_benchmark import penetration
BASE=ROOT/'simulation_capsule_healing/v20261109_01'

def render(name):
    source=BASE/'fluent'/name;version=2;out=BASE/'animations'/(name+f'_v{version}')
    while out.exists():version+=1;out=BASE/'animations'/(name+f'_v{version}')
    out.mkdir(exist_ok=False)
    (out/'render_source_snapshot.py').write_bytes(Path(__file__).read_bytes())
    (out/'frames').mkdir();grid=json.loads((source/'mesh.json').read_text());history=json.loads((source/'history.json').read_text())
    execution=json.loads((source/'execution.json').read_text());(out/'execution_at_render.json').write_text(json.dumps(execution,indent=2));(out/'history_snapshot.json').write_text(json.dumps(history,indent=2))
    partial=execution['status']=='RUNNING'
    cmap=LinearSegmentedColormap.from_list('gas_to_liquid',['#172532','#05d3bb'])
    ts=np.array([r['time_s'] for r in history]);xs=np.array([r['x_volume_m'] for r in history])*1e6
    fig=plt.figure(figsize=(16,9),dpi=120,facecolor='#eef2f6');gs=fig.add_gridspec(4,2,height_ratios=[1,1.7,2,2],hspace=.65,wspace=.3)
    manifest=[]
    for k,row in enumerate(history):
        field=source/f"field_{row['index']:04d}.npz";a=np.load(field);xyz=a['xyz'];alpha=a['alpha']
        ix=np.floor(xyz[:,0]/grid['L_m']*grid['nx']).astype(int);iy=np.floor(xyz[:,1]/grid['h_m']*grid['ny']).astype(int)
        cell_keys=iy*grid['nx']+ix
        if not np.array_equal(np.sort(cell_keys),np.arange(grid['cells'])):raise ValueError('Incomplete or duplicate cell coordinates')
        order=np.argsort(cell_keys);z=alpha[order].reshape(grid['ny'],grid['nx'])
        if abs(float(a['time_s'])-row['time_s'])>1e-16:raise ValueError('Native time mismatch')
        # Grid coordinates, not raw MPI partition ordering, determine the field image.
        coords=xyz[order].reshape(grid['ny'],grid['nx'],-1)
        if not np.all(np.diff(coords[:,:,0],axis=1)>0):raise ValueError('Unsorted mesh')
        fig.clear();gs=fig.add_gridspec(4,2,height_ratios=[1,1.7,2,2],hspace=.65,wspace=.3)
        fig.suptitle('ANSYS Fluent · computed capillary-flow benchmark',fontsize=23,x=.04,ha='left',fontweight='bold')
        fig.text(.04,.91,f"{name}  |  Physical time {row['time_s']*1e6:.3f} µs  |  {grid['cells']:,} cells",fontsize=13)
        fig.text(.04,.877,('PARTIAL RUN · ' if partial else '')+'SYNTHETIC FIXTURE · reservoir inlet · no capsule rupture, cure or recovery computed',fontsize=12,color='#9b3a17')
        ax=fig.add_subplot(gs[0,:]);im=ax.imshow(z,origin='lower',extent=[0,grid['L_m']*1e6,0,grid['h_m']*1e6],vmin=0,vmax=1,cmap=cmap,aspect='auto',interpolation='nearest');ax.set_title('Full slit (vertical display stretched; axes in µm)',loc='left');ax.set_xlabel('x [µm]');ax.set_ylabel('y [µm]');fig.colorbar(im,ax=ax,label='Liquid volume fraction α',pad=.01,fraction=.025)
        ax=fig.add_subplot(gs[1,:]);ax.imshow(z,origin='lower',extent=[0,grid['L_m']*1e6,0,grid['h_m']*1e6],vmin=0,vmax=1,cmap=cmap,aspect='equal',interpolation='nearest');ax.set_xlim(85,145);ax.set_xlabel('x [µm]');ax.set_ylabel('y [µm]');ax.set_title('Meniscus detail · physical aspect ratio · cell values, no smoothed invented states',loc='left')
        ax=fig.add_subplot(gs[2,0]);ax.plot(ts[:k+1]*1e6,xs[:k+1],color='#058c79',marker='o',ms=3,label='Fluent V/(h·depth)');ax.plot(ts*1e6,penetration(ts)*1e6,'--',color='#808b99',label='Ideal viscous slit reference');ax.set(xlabel='Physical time [µs]',ylabel='Equivalent penetration [µm]');ax.legend(fontsize=9);ax.grid(alpha=.2)
        ax=fig.add_subplot(gs[2,1]);speed=np.hypot(a['u'],a['v']);ax.hist(speed,bins=30,color='#4b7296');ax.set(xlabel='Cell speed [m/s]',ylabel='Cell count',title='Actual native velocity samples');ax.grid(alpha=.2)
        ax=fig.add_subplot(gs[3,:]);ax.axis('off');ax.text(0,.9,f"Liquid volume per unit depth: {row['liquid_volume_m3_unit_depth']:.9e} m²\nVolume-equivalent front: {row['x_volume_m']*1e6:.4f} µm  ·  α range [{alpha.min():.5g}, {alpha.max():.5g}]\nNumerical/physical validation: see comparison report; frame export is not proof of validation.\nPlayback holds recorded states; playback seconds do not represent physical seconds.",fontsize=13,va='top',linespacing=1.8)
        fig.subplots_adjust(top=.82,bottom=.035,left=.07,right=.95)
        target=out/'frames'/f'frame_{k:04d}.png';fig.savefig(target,dpi=120)
        manifest.append(dict(frame=target.name,source_npz=str(field.relative_to(ROOT)),source_sha256=hashlib.sha256(field.read_bytes()).hexdigest(),physical_time_s=row['time_s'],step=row['index']))
    plt.close(fig)
    thumbs=[Image.open(out/'frames'/r['frame']).convert('RGB').resize((960,540)) for r in manifest]
    thumbs[0].save(out/'preview.gif',save_all=True,append_images=thumbs[1:],duration=300,loop=0)
    for x in thumbs:x.close()
    (out/'frame_manifest.json').write_text(json.dumps(manifest,indent=2))
    with Image.open(out/'preview.gif') as g:
        if g.n_frames!=len(manifest):raise ValueError('GIF frame count mismatch')
    print(json.dumps({'frames':len(manifest),'gif':str(out/'preview.gif'),'status':'EXECUTED_NATIVE_FIELD_RENDER_NOT_PHYSICAL_VALIDATION'}))
    return str(out)
if __name__=='__main__':render(sys.argv[1])
