"""Inspect the imported G01 native model and export its Mechanical solver input."""
import json
import os
from traceback import format_exc

platform=ExtAPI.DataModel.Project.Model
analysis=platform.Analyses[0]
geometry=[{"name":str(body.Name),"material":str(body.Material),"id":int(body.ObjectId)}
          for body in platform.Geometry.GetChildren(DataModelObjectCategory.Body,True)]
mesh=analysis.MeshData
record={"analysis":str(analysis.Name),"nodes":int(mesh.NodeCount),"elements":int(mesh.ElementCount),
        "material_bodies":geometry,"working_dir":str(analysis.WorkingDir),"native_gui":True,
        "boundary_objects":[{"name":str(c.Name),"type":str(c.DataModelObjectCategory)} for c in analysis.Children],
        "native_core_in_import":False}
preview=os.path.join(v08,"MECHANICAL_V08_IMPORTED.dat")
if os.path.exists(preview):
    raise RuntimeError("Preview input already exists")
try:
    analysis.WriteInputFile(preview)
    record["input_exported"]=os.path.isfile(preview)
except Exception:
    record["preview_error"]=format_exc()
with open(os.path.join(v08,"MECHANICAL_GUI_INSPECTION.json"),"w") as out:
    json.dump(record,out,indent=2)
