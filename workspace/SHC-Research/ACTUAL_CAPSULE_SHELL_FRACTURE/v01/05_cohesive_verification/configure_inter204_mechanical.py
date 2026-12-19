"""Load the pinned constitutive-law command object in Workbench Mechanical."""
import hashlib
import json
import os

from Ansys.Mechanical.DataModel.Enums import SequenceSelectionType, SolverUnitsControlType, WBUnitSystemType


analysis = ExtAPI.DataModel.Project.Model.Analyses[0]
mesh = analysis.MeshData
assert int(mesh.NodeCount) == 20 and int(mesh.ElementCount) == 2
plan = json.load(open(os.path.join(v11, "INTER204_VERIFICATION_PLAN.json")))
name = "inter204_mode_I.inp"
with open(os.path.join(v11, name), "rb") as stream:
    snippet = stream.read()
assert hashlib.sha256(snippet).hexdigest() == plan["hashes"][name]
settings = analysis.AnalysisSettings
settings.SolverUnits = SolverUnitsControlType.Manual
settings.SolverUnitSystem = WBUnitSystemType.ConsistentMKS
annotation = analysis.AddCommandSnippet()
annotation.Name = "PMMA Mode I conditional traction-separation and unloading"
annotation.Input = snippet
annotation.StepSelectionMode = SequenceSelectionType.First
annotation.IssueSolveCommand = True
analysis.Solution.AddTotalDeformation()
preview = os.path.join(v11, "MECHANICAL_PREVIEW.dat")
assert not os.path.exists(preview)
analysis.WriteInputFile(preview)
