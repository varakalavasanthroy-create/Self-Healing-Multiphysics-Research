"""Attach the frozen cavity functions to the Mechanical model."""
import hashlib
import json
import os

from Ansys.Mechanical.DataModel.Enums import SequenceSelectionType, SolverUnitsControlType, WBUnitSystemType


plan = json.load(open(os.path.join(work, "FROZEN_NATIVE_ACCEPTANCE.json")))
analysis = ExtAPI.DataModel.Project.Model.Analyses[0]
assert int(analysis.MeshData.NodeCount) == 20 and int(analysis.MeshData.ElementCount) == 2
settings = analysis.AnalysisSettings
settings.SolverUnits = SolverUnitsControlType.Manual
settings.SolverUnitSystem = WBUnitSystemType.ConsistentMKS
for name, description, post in [
    ("SEALED_SLIT_COMMAND.inp", "Fixed-topology fluid surface and prescribed blind-slit stroke", False),
    ("SEALED_SLIT_READBACK.inp", "Native cavity pressure, mass, volume and reaction export", True),
]:
    raw = open(os.path.join(work, name), "rb").read()
    assert hashlib.sha256(raw).hexdigest() == plan["hashes"][name]
    annotation = analysis.Solution.AddCommandSnippet() if post else analysis.AddCommandSnippet()
    annotation.Name = description
    annotation.Input = raw
    if not post:
        annotation.StepSelectionMode = SequenceSelectionType.First
        annotation.IssueSolveCommand = True
analysis.Solution.AddTotalDeformation()
preview = os.path.join(work, "MECHANICAL_PREVIEW.dat")
assert not os.path.exists(preview)
analysis.WriteInputFile(preview)
