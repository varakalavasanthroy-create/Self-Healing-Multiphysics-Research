"""Additional diagrams from actual connectivity and solved constrained DOFs."""
import json
from pathlib import Path
import numpy as np
from matplotlib.collections import PolyCollection
import matplotlib.pyplot as plt
import make_figures as f
def run():
    f.records[:]=json.loads((f.BASE/'FIGURE_MANIFEST.json').read_text())
    folder=f.BASE/'mechanical/crack_I_2';m,idx,polys=f.crack_polygons(folder)
    fig,axes=plt.subplots(1,2,figsize=(10,4.8),layout='constrained')
    for ax,width in zip(axes,[1000,80]):
        ax.add_collection(PolyCollection(polys,facecolors='#ecf0f1',edgecolors='#435569',linewidths=.35));ax.set(aspect='equal',xlim=(-width,width),ylim=(-width,width),xlabel='x [µm]',ylabel='y [µm]');ax.plot([-width,0],[0,0],'r-',lw=1)
    axes[0].set_title('(a) Actual3D mesh section');axes[1].set_title('(b) Crack-tip refinement')
    fig.suptitle('S03 · Native SOLID185 connectivity · fixed crack')
    f.export(fig,'S03_crack_tip_mesh','Actual fine3D Mode I model section. 20736 elements total,24 radial by72 angular by12 axial. Linear prisms at the crack front; no quarter-point singularity. Axially elongated elements restrict applicability to this z-invariant benchmark.',[folder/'manifest.json',folder/'execution.json'],'EXECUTED')
    fig=plt.figure(figsize=(13,4.7),layout='constrained');sources=[]
    for j,mode in enumerate(['I','II','III']):
        folder=f.BASE/'mechanical'/f'crack_{mode}_2';m=f.load(folder/'manifest.json');u=f.table(folder/'displacement.csv');umap={int(r['node']):[r['ux_m'],r['uy_m'],r['uz_m']] for r in u};pts=[];vec=[]
        for n,v in m['nodes'].items():
            if abs(v[3]-m['radius_m'])<1e-12 and abs(v[2])<1e-12:
                pts.append(v[:3]);vec.append(umap[int(n)])
        pts=np.array(pts)[::6]*1e6;vec=np.array(vec)[::6]*1e6*100
        ax=fig.add_subplot(1,3,j+1,projection='3d');t=np.linspace(-np.pi,np.pi,60)
        for z in [-1000,1000]:ax.plot(1000*np.cos(t),1000*np.sin(t),z*np.ones_like(t),color='#8293a0',lw=.6)
        ax.plot([-1000,0],[0,0],[0,0],c='red',lw=2)
        ax.quiver(pts[:,0],pts[:,1],pts[:,2],vec[:,0],vec[:,1],vec[:,2],color='#0072b2',arrow_length_ratio=.2)
        ax.set(xlim=(-1400,1400),ylim=(-1400,1400),zlim=(-1400,1400),xlabel='x [µm]',ylabel='y [µm]',zlabel='z [µm]',title='Mode '+mode);ax.set_box_aspect((1,1,1));ax.view_init(25,-55)
        sources +=[folder/'manifest.json',folder/'displacement.csv']
    fig.suptitle('S04 · Actual imposed boundary displacement directions · arrows scaled100×')
    f.export(fig,'S04_boundary_displacements','Cylinder radius1mm, depth2mm, fixed initial crack x<0,y=0; z is crack front. Sampled central-plane outer-boundary nodal displacements of solved models; outer cylinder and both ends carry exact analytical displacements. Arrow magnification100, geometry undeformed. ModeIII displacement is genuinely out of plane. No free-end specimen or propagation claim.',sources,'EXECUTED')
    f.save(f.BASE/'FIGURE_MANIFEST.json',f.records)
    print('Exported2additional connectivity/boundary figures')
if __name__=='__main__':run()
