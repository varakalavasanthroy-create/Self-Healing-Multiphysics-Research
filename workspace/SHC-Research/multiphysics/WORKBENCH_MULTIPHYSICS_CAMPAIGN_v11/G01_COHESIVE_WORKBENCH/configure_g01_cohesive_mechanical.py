import hashlib
import json
import os
from Ansys.Mechanical.DataModel.Enums import SolverUnitsControlType, WBUnitSystemType, SequenceSelectionType

manifest = json.load(open(os.path.join(work, "G01_COHESIVE_WORKBENCH_PLAN.json")))
model = ExtAPI.DataModel.Project.Model
analysis = model.Analyses[0]
assert analysis.MeshData.NodeCount == 155241 and analysis.MeshData.ElementCount == 105591
shell = next(body for body in model.Geometry.GetChildren(DataModelObjectCategory.Body,True)
             if str(body.Material).startswith("MAT2"))
shell.Material = "PMMA - V10 fixed-crack match"
shell.Name = "Spherical PMMA shell"
settings = analysis.AnalysisSettings
settings.SolverUnits = SolverUnitsControlType.Manual
settings.SolverUnitSystem = WBUnitSystemType.ConsistentMKS
settings.NumberOfSteps = 2
settings.CurrentStepNumber = 1
settings.StepEndTime = Quantity("0.1 [s]")
settings.CurrentStepNumber = 2
settings.StepEndTime = Quantity("1 [s]")
for file_name, label, step in [
    ("g01_v11_cz_reference.inp", "V10 closed hydrostatic cavity and V11 cohesive plane", SequenceSelectionType.First),
    ("g01_v11_cz_load.inp", "V10 conditional 50 nm opening in four substeps", SequenceSelectionType.Last),
    ("g01_v11_cz_post.inp", "Native hydrostatic and matrix cohesive results", None),
]:
    with open(os.path.join(work,file_name),"rb") as file:
        raw = file.read()
    assert hashlib.sha256(raw).hexdigest() == manifest["input_sha256"][file_name]
    section = analysis.AddCommandSnippet() if step is not None else analysis.Solution.AddCommandSnippet()
    section.Name = label
    section.Input = raw
    if step is not None:
        section.StepSelectionMode = step
        section.IssueSolveCommand = True
analysis.Solution.AddTotalDeformation()
analysis.Solution.AddEquivalentStress()
analysis.Solution.AddMaximumPrincipalStress()
target = os.path.join(work,"G01_V11_MECHANICAL_PREVIEW.dat")
assert not os.path.exists(target)
analysis.WriteInputFile(target)
