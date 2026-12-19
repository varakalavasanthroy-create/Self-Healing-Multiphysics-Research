"""Render ONLY saved native cell values; overlay actual CAD section meshes."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent

def context(case,level):
    sys.path.insert(0,str(ROOT/'microcapsule_geometry_library/vendor'));import gmsh
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1)
    try:
        gmsh.open(str(BASE/'06_fluent_geometry'/case/f'{case}_assembly_L{level}.xao'))
        gmsh.option.setNumber('Mesh.MeshSizeMin',.001);gmsh.option.setNumber('Mesh.MeshSizeMax',.008);gmsh.model.mesh.generate(2)
        tags,xyz,_=gmsh.model.mesh.getNodes();coords=np.asarray(xyz).reshape(-1,3)[:,:2]*1000;lookup={int(n):i for i,n in enumerate(tags)};regions={}
        for dim,tag in gmsh.model.getPhysicalGroups(2):
            name=gmsh.model.getPhysicalName(dim,tag)
            if name not in ['MATRIX_EPOXY','CAPSULE_SHELL']:continue
            polys=[]
            for surf in gmsh.model.getEntitiesForPhysicalGroup(dim,tag):
                types,_,conns=gmsh.model.mesh.getElements(2,int(surf))
                for typ,conn in zip(types,conns):
                    if typ!=2:raise RuntimeError('Unexpected CAD context element')
                    for tri in np.asarray(conn).reshape(-1,3):polys.append(coords[[lookup[int(n)] for n in tri]])
            regions[name]=polys
        return regions
    finally:gmsh.finalize()

def render(name,evidence_only=False):
    proof=json.loads((BASE/'14_numerical_verification'/f'{name}_acceptance.json').read_text())
    if evidence_only:
        evidence=json.loads((BASE/'14_numerical_verification'/f'{name}_evidence_animation.json').read_text())
        if evidence['status']!='TRACEABILITY_PASSED':raise RuntimeError('Actual transient evidence checks failed; no diagnostic movie')
    elif proof['release_animation_acceptance']!='PASSED':raise RuntimeError('Do not render a claimed release movie before acceptance')
    source=BASE/'08_fluent_cases'/name;state=json.loads((source/'execution.json').read_text());h=json.loads((source/'history.json').read_text());g=state['geometry'];case=g['case_id'];level=state['configuration']['level']
    out=BASE/'11_animation_frames'/name/('annotated_evidence' if evidence_only else 'annotated');out.mkdir(exist_ok=False)
    topo=np.load(BASE/'07_fluent_meshes'/f'{case}_L{level}'/'topology.npz');polys=topo['points'][topo['triangles']]*1e6;ctx=context(case,level)
    cmap=LinearSegmentedColormap.from_list('gas_liquid',['#182733','#02d6b2'])
    ts=np.array([r['physical_time_s'] for r in h])*1e6;caps=np.array([r['capsule_liquid_m3'] for r in h])/h[0]['total_liquid_m3']*100;fill=np.array([r['crack_filling_fraction'] for r in h])*100
    frames=[];plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    for i,r in enumerate(h):
        a=np.load(BASE/r['npz']);fig=plt.figure(figsize=(16,9),dpi=120,facecolor='#edf2f6');gs=fig.add_gridspec(2,3,height_ratios=[3,1.4],hspace=.38,wspace=.4)
        fig.suptitle(f'ANSYS Fluent 2026 R1 · finite microcapsule release · {case}',fontsize=21,fontweight='bold',x=.05,ha='left',y=.98)
        fig.text(.05,.925,f"Actual physical time {r['physical_time_s']*1e6:.3f} µs · native step {r['step']} · {g['cells']:,} cells",fontsize=15)
        fig.text(.05,.89,('DIAGNOSTIC NATIVE RESULT · resolution screen failed/open · ' if evidence_only else '')+'Prescribed openings; no computed fracture/cure/recovery',color='#8b3e13',fontsize=11)
        ax=fig.add_subplot(gs[0,:2]);ax.set_facecolor('#f7f9fb')
        for region,color in [('MATRIX_EPOXY','#c4c9cf'),('CAPSULE_SHELL','#2466b0')]:ax.add_collection(PolyCollection(ctx[region],facecolors=color,edgecolors='none'))
        pc=PolyCollection(polys,array=a['alpha'],cmap=cmap,clim=(0,1),edgecolors='none');ax.add_collection(pc)
        ax.set(xlim=(-150,290),ylim=(-140,140),aspect='equal',xlabel='x [µm]',ylabel='y [µm]',title='Actual matrix/shell CAD and computed fluid cells')
        fig.colorbar(pc,ax=ax,label='Liquid VOF α [1]',shrink=.8,pad=.02)
        ax=fig.add_subplot(gs[0,2]);ax.add_collection(PolyCollection(ctx['CAPSULE_SHELL'],facecolors='#2466b0',edgecolors='none'));ax.add_collection(PolyCollection(polys,array=a['alpha'],cmap=cmap,clim=(0,1),edgecolors='none'))
        ax.set(xlim=(80,145),ylim=(-18,18),aspect='equal',xlabel='x [µm]',ylabel='y [µm]',title='Opening / crack detail')
        ax=fig.add_subplot(gs[1,0]);ax.plot(ts[:i+1],caps[:i+1],color='#0072b2');ax.set(xlim=(0,ts[-1]),xlabel='Physical time [µs]',ylabel='Core liquid / initial inventory [%]',title='Actual capsule depletion');ax.ticklabel_format(useOffset=False,axis='y')
        ax=fig.add_subplot(gs[1,1]);ax.plot(ts[:i+1],fill[:i+1],color='#009e73');ax.set(xlim=(0,ts[-1]),ylim=(0,max(1,fill.max()*1.1)),xlabel='Physical time [µs]',ylabel='Liquid / crack void volume [%]',title='Actual crack filling')
        ax=fig.add_subplot(gs[1,2]);ax.axis('off');ax.text(0,.95,f"Core liquid: {r['capsule_liquid_m3']*1e12:.6f} nL\nCrack liquid: {r['crack_liquid_m3']*1e12:.6f} nL\nEquivalent occupied length: {r['equivalent_crack_liquid_length_m']*1e6:.3f} µm\nMax saved speed: {r['max_speed_m_s']:.3g} m/s\nMass residual: {proof['frame_to_time'][i]['mass_balance_relative']:.3g}\n2D fixed reporting depth: {g['equivalent_depth_m']*1e6:.1f} µm",va='top',linespacing=1.65)
        fig.text(.05,.025,'Saved solver states only; no physical interpolation. Fixed walls and prescribed openings. Mesh/time independence and target validation remain open.',fontsize=10)
        fig.subplots_adjust(top=.84,bottom=.115,left=.07,right=.96)
        frame=out/f'frame_{i:04d}.png';fig.savefig(frame,dpi=120);plt.close(fig)
        frames.append({'frame':frame.relative_to(BASE).as_posix(),'native_field':r['npz'],'native_field_sha256':r['npz_sha256'],'native_data':r['data_file'],'native_data_sha256':r['data_sha256'],'native_image':r['native_png'],'physical_time_s':r['physical_time_s'],'step':r['step']})
    video=BASE/'12_animation_videos'/name;video.mkdir(exist_ok=False)
    imgs=[Image.open(BASE/r['frame']).convert('RGB').resize((960,540)) for r in frames]
    imgs[0].save(video/'preview.gif',save_all=True,append_images=imgs[1:],duration=250,loop=0)
    for im in imgs:im.close()
    (video/'frame_to_time.json').write_text(json.dumps(frames,indent=2),encoding='utf-8')
    # Cell inventory exported for independent MATLAB integration, not just a copy of Python totals.
    a0=np.load(BASE/h[0]['npz']);af=np.load(BASE/h[-1]['npz']);xy=topo['centres'];core=(xy**2).sum(axis=1)<g['Ri_m']**2;crack=xy[:,0]>=g['Ro_m']
    table=np.column_stack([xy,topo['areas'],a0['alpha'],af['alpha'],core,crack]);np.savetxt(source/'cell_inventory.csv',table,delimiter=',',header='x_m,y_m,area_m2,alpha_initial,alpha_final,is_core,is_crack',comments='')
    print(json.dumps({'case':name,'frames':len(frames),'source':'Actual native finite-volume fields','rendered':str(out)},indent=2))
if __name__=='__main__':render(sys.argv[1])
