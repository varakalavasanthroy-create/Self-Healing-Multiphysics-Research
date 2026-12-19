"""Render actual saved tetrahedra, with no solver result fields."""
import sys,json
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh,pyvista as pv

def main():
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0)
    evidence={}
    try:
        gmsh.open(str(BASE/'meshes/G01/G01_Mechanical_solid_coarse.msh'))
        ns,xyz,_=gmsh.model.mesh.getNodes();ns=np.asarray(ns);xyz=np.asarray(xyz).reshape(-1,3);order=np.argsort(ns);sortedtags=ns[order]
        grids={}
        for dim,g in gmsh.model.getPhysicalGroups(3):
            name=gmsh.model.getPhysicalName(dim,g);cells=[];element_ids=[]
            for v in gmsh.model.getEntitiesForPhysicalGroup(dim,g):
                types,ids,connect=gmsh.model.mesh.getElements(3,int(v))
                for typ,es,conn in zip(types,ids,connect):
                    if typ!=4:continue
                    indices=order[np.searchsorted(sortedtags,np.asarray(conn))].reshape(-1,4)
                    cells.append(indices);element_ids.extend(es)
            conn=np.concatenate(cells);flat=np.column_stack([np.full(len(conn),4),conn]).ravel()
            grids[name]=pv.UnstructuredGrid(flat,np.full(len(conn),10,np.uint8),xyz)
            evidence[name]={'tetrahedra':len(conn)}
            if name=='CAPSULE_SHELL':
                maxedge=gmsh.model.mesh.getElementQualities(element_ids,'maxEdge')
                evidence[name].update(max_edge_um_median=float(np.median(maxedge)*1000),shell_reference_thickness_um=1.8,through_thickness_accuracy='NOT_ESTABLISHED_REQUIRES_SHELL_STRESS_CONVERGENCE')
    finally:gmsh.finalize()
    p=pv.Plotter(off_screen=True,window_size=(1600,1200));p.set_background('white')
    colors={'MATRIX_EPOXY':'#b8b8b8','CAPSULE_SHELL':'#2475c4','CAPSULE_CORE':'#31b866'}
    for name,g in grids.items():p.add_mesh(g.clip(normal='z',origin=(0,0,0)),color=colors[name],show_edges=True,edge_color='#444444',line_width=.3)
    p.add_text('G01 | Actual coarse tetrahedral solid mesh | CAD units mm\n132161 cells; preliminary geometry mesh, not stress/fracture verified',font_size=14,color='black')
    p.add_axes();p.view_isometric();p.reset_camera();p.screenshot(str(BASE/'previews/G01/solid_mesh_section.png'));p.close()
    (BASE/'validation/G01_mesh_resolution_evidence.json').write_text(json.dumps(evidence,indent=2))
    print(evidence)
if __name__=='__main__':main()
