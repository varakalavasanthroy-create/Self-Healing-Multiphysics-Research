"""Stage an isolated Workbench overlay of the exact V10 solids and pressure-volume law."""

import hashlib
import json
from pathlib import Path

from audit_g01_cohesive_topology import CDB, HERE, PREVIOUS

WORK = HERE / "G01_COHESIVE_WORKBENCH"
POST = """! Preserve the native saved-state cohesive element records.
FINISH
/POST1
FILE,file,rst
ALLSEL,ALL
SET,FIRST
*GET,v11sets,ACTIVE,0,SET,NSET
*CFOPEN,v11_matrix_czm_results,csv
*VWRITE
('set,element,time,traction_min_Pa,traction_max_Pa,separation_m,shear_xy_Pa,shear_xz_Pa,raw_damage_energy')
*DO,v11i,1,v11sets
*IF,v11i,GT,1,THEN
SET,NEXT
*ENDIF
ESEL,S,TYPE,,90
*GET,v11t,ACTIVE,0,SET,TIME
ETABLE,ERAS
ETABLE,trlo,SS,X,MIN
ETABLE,trhi,SS,X,MAX
ETABLE,sep,SD,X
ETABLE,sh1,SS,XY
ETABLE,sh2,SS,XZ
ETABLE,rawdam,SEND,DAMAGE
*DO,v11e,109294,109504
*GET,v11trlo,ELEM,v11e,ETAB,trlo
*GET,v11trhi,ELEM,v11e,ETAB,trhi
*GET,v11sep,ELEM,v11e,ETAB,sep
*GET,v11sh1,ELEM,v11e,ETAB,sh1
*GET,v11sh2,ELEM,v11e,ETAB,sh2
*GET,v11damage,ELEM,v11e,ETAB,rawdam
*VWRITE,v11i,v11e,v11t,v11trlo,v11trhi,v11sep,v11sh1,v11sh2,v11damage
(F5.0,',',F10.0,7(',',ES15.7))
*ENDDO
*ENDDO
*CFCLOS
ALLSEL,ALL
SET,LAST
FINISH
"""

JOURNAL = r'''import hashlib
import json
import os
import traceback

work = r"{work}"
project = os.path.join(work, "G01_Cohesive_V11.wbpj")
manifest = json.load(open(os.path.join(work, "G01_COHESIVE_WORKBENCH_PLAN.json")))
assert not GetAllSystems() and not os.path.exists(project)
mesh = r"{mesh}"
with open(mesh,"rb") as f:
    assert hashlib.sha256(f.read()).hexdigest() == manifest["original_mesh_sha256"]

with open(os.path.join(work,"WORKBENCH_G01_COHESIVE_PREPROCESS.log"),"w") as out:
    try:
        Save(FilePath=project)
        external=GetTemplate(TemplateName="External Model").CreateSystem()
        external.DisplayText="V10 verified G01 solid mesh and crack"
        intake=external.GetContainer(ComponentName="Setup")
        intake.AddDataFile(FilePath=mesh)
        intake.GetExternalModelData().FilesData[0].GetDataProperty().SetUnitSystem(System="MKS_STANDARD")
        structural=GetTemplate(TemplateName="Static Structural",Solver="ANSYS").CreateSystem(Position="Right",RelativeTo=external)
        structural.DisplayText="G01 conditional Mode I matrix cohesive plane"
        setup=external.GetComponent(Name="Setup")
        setup.TransferData(TargetComponent=structural.GetComponent(Name="Model"))
        setup.TransferData(TargetComponent=structural.GetComponent(Name="Engineering Data"))
        setup.Update(AllDependencies=True)
        structural.GetComponent(Name="Engineering Data").Update(AllDependencies=True)
        ed=structural.GetContainer(ComponentName="Engineering Data")
        mat=ed.CreateMaterial(Name="PMMA - V10 fixed-crack match")
        elastic=mat.CreateProperty(Name="Elasticity",Behavior="Isotropic",Qualifiers={{"Definition":"","Behavior":"Isotropic"}})
        elastic.SetData(Variables=["Young's Modulus","Poisson's Ratio"],Values=[["2386 [MPa]"],["0.37"]])
        structural.GetComponent(Name="Model").Update(AllDependencies=True)
        Save(Overwrite=True)
        model=structural.GetContainer(ComponentName="Model")
        model.Edit(Interactive=True)
        model.SendCommand(Language="Python",Command="work=r'"+work+"';execfile(r'"+work+"/configure_g01_cohesive_mechanical.py')")
        Save(Overwrite=True)
        out.write("Configured the native G01 model and saved the Mechanical preview. No solve dispatched.\n")
    except Exception:
        out.write(traceback.format_exc())
'''

MECHANICAL = r'''import hashlib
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
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, data):
    with (WORK / name).open("x", encoding="utf8", newline="\n") as stream:
        stream.write(data.rstrip() + "\n")


def main():
    topology = json.loads((HERE / "G01_COHESIVE_TOPOLOGY.json").read_text(encoding="utf8"))
    v10 = json.loads((PREVIOUS / "MECHANICAL_V10_PLAN.json").read_text(encoding="utf8"))
    snippet = HERE / "G01_COHESIVE_INTERFACE.inp"
    assert digest(snippet) == topology["file_sha256"][snippet.name]
    assert digest(CDB) == v10["required_original_cdb_sha256"]
    parts = {p: PREVIOUS / p for p in v10["snippet_sha256"]}
    assert all(digest(file) == v10["snippet_sha256"][p] for p, file in parts.items())

    original = parts["g01_v10_pv_reference.inp"].read_text(encoding="ascii")
    transition = "FINISH\n/SOLU\nNROPT,FULL"
    assert original.count(transition) == 1
    overlay = snippet.read_text(encoding="ascii").rstrip() + "\n"
    complete = original.replace(transition, overlay + transition)
    assert complete.replace(overlay, "") == original
    assert complete.index("ESURF,155242") < complete.index("ET,90,INTER204") < complete.index("NROPT,FULL")

    WORK.mkdir(exist_ok=False)
    save("g01_v11_cz_reference.inp", complete)
    save("g01_v11_cz_load.inp", parts["g01_v10_pv_load.inp"].read_text(encoding="ascii"))
    save("g01_v11_cz_post.inp", parts["g01_v10_hydro_post.inp"].read_text(encoding="ascii").rstrip() + "\n" + POST)
    save("configure_g01_cohesive.wbjn", JOURNAL.format(work=WORK.as_posix(), mesh=CDB.as_posix()))
    save("configure_g01_cohesive_mechanical.py", MECHANICAL)
    plan = {
        "decision": "PREPROCESS_ONLY_PENDING_NATIVE_CONSTITUTIVE_AND_RESOURCE_GUARDS",
        "original_mesh_sha256": digest(CDB), "original_geometry": "G01_C01_M1",
        "matched_matrix_E_Pa": 3.4e9, "matched_shell_E_Pa": 2.386e9, "matched_shell_nu": 0.37,
        "matched_HSFLD242_elements": 3702, "retained_pressure_volume_table_points": 82,
        "maximum_support_opening_m": 50e-9, "unchanged_solve_controls": "Full Newton. Zero load and four saved loaded states.",
        "cohesive_elements": topology["cohesive_elements"],
        "new_ties": topology["prospective_strip_rim_nodes_with_equal_displacement"] * 3,
        "source_admission_scope": "Conditional matrix-plane numerical study. Physical growth and interface or shell property verification require separate evidence.",
        "input_sha256": {path.name: digest(path) for path in WORK.glob("*.inp")},
        "topology_sha256": digest(HERE / "G01_COHESIVE_TOPOLOGY.json"),
        "frozen_comparison_checks": {
            "positive_cavity_pressure_floor_Pa": 30000,
            "projected_gap_arithmetic_tolerance_m": 2e-15,
            "maximum_relative_work_energy_error": 0.005,
            "maximum_native_EOS_pressure_discrepancy_Pa": 250.0,
            "maximum_fluid_mass_change_fraction": 1e-6,
            "maximum_shear_to_peak_normal_traction_fraction_for_Mode_I_interpretation": 0.1,
            "pre_damage_stiffness_sensitivity": "Verify response against a second numerically admissible alpha and evaluate strip-length or remesh sensitivity before any positive-growth interpretation.",
        },
    }
    save("G01_COHESIVE_WORKBENCH_PLAN.json", json.dumps(plan, indent=2))
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
