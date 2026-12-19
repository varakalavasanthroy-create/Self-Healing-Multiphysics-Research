"""Prescribed open G12 solid complement; no rupture prediction or flow solve."""
import json,sys,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh
import pyvista as pv
from audit_preview import poly

def main():
    root=BASE/'cad/v6/G12';dest=BASE/'fluent/G12';d=json.loads((root/'validation.json').read_text())
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setString('Geometry.OCCTargetUnit','MM')
    try:
        o=gmsh.model.occ;fluid=o.importShapes(str(root/'G12_Fluent.brep'));o.synchronize();L=d['cell_side_mm'];r=.09;ri=.0882
        outer=[(3,o.addSphere(0,0,0,r))];core=[(3,o.addSphere(0,0,0,ri))]
        shell=o.cut(o.copy(outer),core)[0];shell=o.cut(shell,o.copy(fluid))[0]
        matrix=o.cut([(3,o.addBox(-L/2,-L/2,-L/2,L,L,L))],outer)[0];matrix=o.cut(matrix,o.copy(fluid))[0];o.synchronize()
        regions={'MATRIX_EPOXY':matrix,'CAPSULE_SHELL':shell,'FLUID_CAVITY':fluid};volumes={k:sum(o.getMass(3,t) for dim,t in vs) for k,vs in regions.items()}
        overlap={}
        for name,solid in [('matrix',matrix),('shell',shell)]:
            intersection,_=o.intersect(o.copy(solid),o.copy(fluid));overlap[name]=sum(o.getMass(3,t) for dim,t in intersection if dim==3);o.remove(intersection,recursive=True)
        for name,vs in regions.items():gmsh.model.setPhysicalName(3,gmsh.model.addPhysicalGroup(3,[t for dim,t in vs]),name)
        o.synchronize();before=sum(volumes.values())
        for ext in ['brep','step','xao']:gmsh.write(str(dest/f'G12_Preopened_PairedAssembly.{ext}'))
        gmsh.model.add('roundtrip');o.importShapes(str(dest/'G12_Preopened_PairedAssembly.step'));o.synchronize();after=sum(o.getMass(3,t) for dim,t in gmsh.model.getEntities(3))
        result={'classification':'PRESCRIBED_PREOPENED_GEOMETRY_NOT_PREDICTED_RUPTURE','units':'mm','regions_mm3':volumes,'solid_fluid_overlap_mm3':overlap,'volume_partition_relative_error':abs(before/L**3-1),'STEP_total_volume_reimport_pass':math.isclose(before,after,rel_tol=2e-6),'initial_liquid_mm3':d['core_initial_inventory_mm3'],'initial_gas_mm3':volumes['FLUID_CAVITY']-d['core_initial_inventory_mm3'],'structural_handoff_verified':False,'notes':'CFD-compatible solid complement of the SAME prescribed G12 fluid cavity, including both endpoint channels and enlarged left gas vent. Different from the frozen Mechanical G12 scaffold. Solid and fluid inventories are separate; no overlap by OCC intersections.'}
        (dest/'paired_assembly_validation.json').write_text(json.dumps(result,indent=2));gmsh.clear()
        gmsh.open(str(root/'G12_Fluent.xao'));gmsh.option.setNumber('Mesh.MeshSizeMax',.012);gmsh.model.mesh.generate(2)
        fluidmesh=poly([tag for dim,tag in gmsh.model.getEntities(2)]);fluidmesh.save(str(BASE/'previews/G12/fluid_cavity.vtp'))
    finally:gmsh.finalize()
    for name,view in [('fluid_isometric','iso'),('fluid_top','xy')]:
        p=pv.Plotter(off_screen=True,window_size=(1600,1000));p.set_background('white')
        p.add_mesh(fluidmesh,color='#15b5cf',opacity=.65,show_edges=False)
        p.add_text('G12 | Actual finite connected CAD fluid cavity\nCyan: core cavity + prescribed slots; initial liquid inventory 2.87405e-12 m3\nPre-opened geometry; no rupture, flow or curing simulated',font_size=14,color='black')
        p.add_axes();p.view_isometric() if view=='iso' else p.view_xy();p.reset_camera();p.screenshot(str(BASE/'previews/G12'/f'{name}.png'));p.close()
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
