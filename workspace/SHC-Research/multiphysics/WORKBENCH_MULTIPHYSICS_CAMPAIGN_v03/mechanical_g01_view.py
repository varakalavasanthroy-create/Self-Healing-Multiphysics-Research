import os
import traceback

model=ExtAPI.DataModel.Project.Model
mesh=ExtAPI.DataModel.MeshDataByName("Global")
with open(os.path.join(v03,"G01_MECHANICAL_IMPORT_VERIFICATION.txt"),"w") as log:
    log.write("Native solid mesh imported. Nodes %d, elements %d\n" % (len(mesh.NodeIds),len(mesh.ElementIds)))
    for axis in ("X","Y","Z"):
        coord=[getattr(mesh.NodeById(i),axis) for i in mesh.NodeIds]
        log.write("%s range in mesh API coordinates %.12g %.12g\n" % (axis,min(coord),max(coord)))
    for body in model.Geometry.GetChildren(DataModelObjectCategory.Body,True):
        log.write("Geometry body: %s, material %s\n" % (body.Name,body.Material))
    assert len(mesh.ElementIds)==105591 and len(mesh.NodeIds)==155241
    model.Mesh.Activate()
    Graphics.Camera.SetFit()
    Graphics.ExportImage(os.path.join(v03,"G01_WORKBENCH_MESH.png"), GraphicsImageExportFormat.PNG,
                         Ansys.Mechanical.Graphics.GraphicsImageExportSettings())
