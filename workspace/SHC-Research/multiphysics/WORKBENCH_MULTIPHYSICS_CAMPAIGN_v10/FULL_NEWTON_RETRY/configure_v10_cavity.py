
"""Configure and pin the actual Mechanical graphical analysis, without solving."""
import hashlib
import json
import os
from Ansys.Mechanical.DataModel.Enums import SolverUnitsControlType, WBUnitSystemType, SequenceSelectionType

def hash_file(p):
    with open(p,"rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

analysis=ExtAPI.DataModel.Project.Model.Analyses[0]
assert analysis.MeshData.NodeCount==155241 and analysis.MeshData.ElementCount==105591
shell=next(body for body in ExtAPI.DataModel.Project.Model.Geometry.GetChildren(DataModelObjectCategory.Body,True)
           if str(body.Material).startswith("MAT2"))
shell.Material="PMMA - G01 shell modulus sensitivity"
shell.Name="Spherical PMMA shell"
library=analysis.AnalysisSettings
library.SolverUnits=SolverUnitsControlType.Manual
library.SolverUnitSystem=WBUnitSystemType.ConsistentMKS
library.NumberOfSteps=2
library.CurrentStepNumber=1
library.StepEndTime=Quantity("0.1 [s]")
library.CurrentStepNumber=2
library.StepEndTime=Quantity("1 [s]")
plan=json.load(open(os.path.join(v10,"MECHANICAL_V10_PLAN.json")))
for fname, label, where in [
    ("g01_v10_pv_reference.inp","Conditional P-V cavity and zero opening",SequenceSelectionType.First),
    ("g01_v10_pv_load.inp","50 nm four-substep opening",SequenceSelectionType.Last),
    ("g01_v10_hydro_post.inp","Native HDSP volume and mass readback",None)]:
    path=os.path.join(v10,fname)
    assert hash_file(path)==plan["snippet_sha256"][fname]
    snippet=analysis.AddCommandSnippet() if where is not None else analysis.Solution.AddCommandSnippet()
    snippet.Name=label
    snippet.Input=open(path).read()
    if where is not None:
        snippet.StepSelectionMode=where
        snippet.IssueSolveCommand=True
analysis.Solution.AddTotalDeformation()
analysis.Solution.AddEquivalentStress()
analysis.Solution.AddMaximumPrincipalStress()
preview=os.path.join(v10,"MECHANICAL_V10_PREVIEW.dat")
assert not os.path.exists(preview)
analysis.WriteInputFile(preview)
with open(os.path.join(v10,"MECHANICAL_GUI_CONFIGURATION.json"),"w") as out:
    json.dump({"nodes":int(analysis.MeshData.NodeCount),"initial_solid_elements":int(analysis.MeshData.ElementCount),
          "number_of_steps":int(library.NumberOfSteps),"solver_units":str(library.SolverUnitSystem),
          "native_preview_sha256":hash_file(preview),"named_environment":[str(o.Name) for o in analysis.Children]},
          out,indent=2)
