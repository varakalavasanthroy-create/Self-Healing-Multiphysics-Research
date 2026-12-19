
"""Install the coupled cavity and export the actual Mechanical deck for independent checking."""
import hashlib
import json
import os
from Ansys.Mechanical.DataModel.Enums import SolverUnitsControlType, WBUnitSystemType, SequenceSelectionType

project=ExtAPI.DataModel.Project
analysis=project.Model.Analyses[0]
library=analysis.AnalysisSettings
assert project.Model.Analyses.Count==1
assert analysis.MeshData.NodeCount==155241 and analysis.MeshData.ElementCount==105591
preview=os.path.join(v08,"MECHANICAL_V08_COUPLED_PREVIEW.dat")
assert not os.path.exists(preview)
source=os.path.join(os.path.dirname(v08),"WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04","coupled_g01_mode_i.inp")
with open(source,"rb") as original:
    raw=original.read()
digest=hashlib.sha256(raw).hexdigest()
assert digest=="ad94c3681a3ecb12abfbd685db77f0c6333fdadbf6cbf3fd58e9f275da555193"
lines=raw.splitlines()
assert lines[472027]=="ESEL,S,MAT,,2" and lines[500248]=="NSUBST,4,4,4"
cavity=open(os.path.join(v08,"mechanical_cavity_template.inp")).read().replace("! @V08_SHELL_SCOPE@","ESEL,S,MAT,,2")
assert cavity.count("NSEL,A,NODE,,")==7406 and cavity.count("\nD,")==20586
library.SolverUnits=SolverUnitsControlType.Manual
library.SolverUnitSystem=WBUnitSystemType.ConsistentMKS
snippet=next((item for item in analysis.Children if str(item.Name)=="G01 sealed hydrostatic cavity and supports"),None)
if snippet is None:
    snippet=analysis.AddCommandSnippet()
    snippet.Name="G01 sealed hydrostatic cavity and supports"
snippet.Input=cavity
snippet.StepSelectionMode=SequenceSelectionType.First
snippet.IssueSolveCommand=True
solution=analysis.Solution
if not any(str(child.Name)=="Total Deformation" for child in solution.Children):
    solution.AddTotalDeformation()
    solution.AddEquivalentStress()
    solution.AddMaximumPrincipalStress()
analysis.WriteInputFile(preview)
assert os.path.isfile(preview)
with open(os.path.join(v08,"MECHANICAL_COUPLED_CONFIG.json"),"w") as report:
    json.dump({"source_deck_sha256":digest,"preview":os.path.basename(preview),
               "mechanical_units":str(library.SolverUnitSystem),"command_name":str(snippet.Name),
               "snippet_utf8_sha256":hashlib.sha256(cavity).hexdigest(),
               "analysis_children":[str(child.Name) for child in analysis.Children]},report,indent=2)
