"""Render actual saved mesh/DPF tables, never invented ANSYS screenshots."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shc.architecture_state import BASE,file_sha,utc

def main():
    record=json.loads((BASE/'RECOVERY_PROOF_REQUEST.json').read_text());parent=BASE/'runs'/record['case_id'];report=json.loads((parent/'verification.json').read_text());assert report['passed']
    output=BASE/'figures';output.mkdir(exist_ok=True)
    data=np.load(parent/'mesh_2/mesh.npz');points=data['nodes']*1e6;tets=data['elements'];regions=data['materials']
    grid=pv.UnstructuredGrid(np.column_stack([np.full(len(tets),4),tets]).ravel(),np.full(len(tets),pv.CellType.TETRA),points)
    grid.cell_data['region']=regions;centres=grid.cell_centers().points
    def plot(name,title):
        p=pv.Plotter(off_screen=True,window_size=(1400,1000));p.set_background('#f4f6fa');p.add_text(title,font_size=16,color='#16283c',position='upper_left')
        p.add_text('Actual saved tetrahedral geometry / Mechanical APDL RST via PyDPF\nSynthetic homogeneous elastic limit; not physical PMMA/DCPD validation',font_size=11,color='#33485f',position='lower_left')
        p.add_bounding_box(color='#33485f');p.add_axes();return p
    p=plot('geometry','Corrected cube L=312.564 um; capsule D=180 um; shell t=1.8 um')
    p.add_mesh(grid.extract_cells((regions==1)&(centres[:,0]<0)),color='#aeb9c6',opacity=.5,show_edges=False)
    p.add_mesh(grid.extract_cells(regions==2),color='#ddaa35',opacity=.85)
    p.add_mesh(grid.extract_cells((regions==3)&(centres[:,0]>0)),color='#168a99')
    p.camera_position='iso';p.show(screenshot=str(output/'actual_geometry.png'),auto_close=True)
    p=plot('mesh','Actual finest mesh: 21,533 nodes / 122,880 SOLID285 tetrahedra')
    p.add_mesh(grid.extract_cells(centres[:,0]<0),scalars='region',cmap=['#aeb9c6','#ddaa35','#168a99'],show_edges=True,edge_color='#22354a',line_width=.3,show_scalar_bar=False)
    p.camera_position='iso';p.show(screenshot=str(output/'actual_mesh.png'),auto_close=True)
    stress=np.genfromtxt(parent/'mesh_2/stress_energy.csv',delimiter=',',names=True);grid.cell_data['sigma_x_kPa']=stress['sx_pa']/1000
    p=plot('stress','Actual axial stress: sigma_x = 340 kPa (homogeneous patch)')
    p.add_mesh(grid.clip(normal=(1,0,0),origin=(0,0,0)),scalars='sigma_x_kPa',clim=(0,340),cmap='viridis',scalar_bar_args={'title':'sigma_x [kPa]','vertical':True,'position_x':.85,'position_y':.25,'height':.55,'color':'#16283c'})
    p.camera_position='iso';p.show(screenshot=str(output/'actual_stress.png'),auto_close=True)
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained');rows=report['meshes'];x=[r['elements'] for r in rows]
    axes[0].plot(x,[r['capsule_volume_geometry_relative_error']*100 for r in rows],'o-');axes[0].axhline(.5,color='tab:red',ls='--',label='Declared finest-mesh limit0.5%');axes[0].set(xlabel='Tetrahedral elements',ylabel='Capsule volume approximation error (%)');axes[0].legend()
    for field,label in [('stress_relative_error','Stress'),('energy_relative_error','Native strain energy'),('reaction_relative_error','Reaction')]:axes[1].loglog(x,[r[field] for r in rows],'o-',label=label)
    axes[1].axhline(2e-6,color='tab:red',ls='--',label='Declared elastic limit');axes[1].set(xlabel='Tetrahedral elements',ylabel='Relative error');axes[1].legend(fontsize=8)
    fig.suptitle('Actual numerical verification; GCI is not identifiable for an exact affine patch');fig.savefig(output/'mesh_study.png',dpi=180);plt.close(fig)
    facts={'execution_id':'architecture_f_20261108_01','observed_at':utc(),'case_id':record['case_id'],'source_mesh_sha256':file_sha(parent/'mesh_2/mesh.npz'),'source_stress_sha256':file_sha(parent/'mesh_2/stress_energy.csv'),
        'images':{p.name:file_sha(p) for p in output.glob('*.png')},'scope':'Scientific renders of actual files; not screenshots of Workbench/Fluent GUI; no target rupture/cure data'}
    (output/'PROVENANCE.json').write_text(json.dumps(facts,indent=2));print(json.dumps(facts,indent=2))

if __name__=='__main__':main()
