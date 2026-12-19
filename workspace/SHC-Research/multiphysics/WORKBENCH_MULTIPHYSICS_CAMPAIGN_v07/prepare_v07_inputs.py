"""Prepare dimensioned references from the saved G01 and A03 evidence."""
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
V06 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")
STAGE = HERE.with_name("v20261115_02")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(name, data):
    with (HERE/name).open("x", encoding="utf-8") as stream:
        json.dump(data,stream,indent=2,allow_nan=False)


def main():
    route=V06/"REPRODUCIBLE_EVIDENCE_PACKAGE.zip"
    assert sha(route)==read(V06/"PACKAGE_VERIFICATION.json")["sha256"]
    inherited = ("MODE_I_NUMERICAL_ADMISSION.json","G01_V06_SCALING.json","UPDATED_240_CASE_REGISTRY.csv")
    with ZipFile(route) as archive:
        for name in inherited:
            assert (V06/name).read_bytes()==archive.read(name)
    baseline=STAGE/"runs/G01_C01_M1/L0_A03"
    mesh=STAGE/"meshes/L0/mesh.npz"
    p=read(baseline/"input.json")
    assert p["case_id"]=="G01_C01_M1" and p["core_bulk_Pa"]==1.5e9
    assert sha(baseline/"model.inp")==p["deck_sha256"] and sha(mesh)==p["mesh_sha256"]
    r=read(baseline/"metrics.json")
    with np.load(mesh) as m:
        mat=m["material"]
    values=np.genfromtxt(baseline/"stress_energy.csv",delimiter=",",names=True,encoding="ascii")
    assert np.array_equal(values["element"],np.arange(1,len(mat)+1))
    assert np.isclose(values["s1"][mat==2].max(),r["shell_max_element_principal_stress_Pa"])
    material=V06/"EPOXY_FRACTURE_PROPERTY_EVIDENCE.csv"
    with material.open(encoding="utf-8",newline="") as source:
        rows=list(csv.DictReader(source))
    assert any(x["property"]=="matrix Mode I K_Ic" and x["classification"]=="UNCALIBRATED_FIXTURE" for x in rows)
    flux=V06/"A03_VOF_EACH_ITERATION_01/BASELINE_SETTINGS.json"
    controls=read(flux)["controls"]
    source_paper=HERE.parents[1]/"imports/analytical-9e20085dd0f6/research/PAPER_BY_PAPER_EXTRACTION/F22_B_JMSC.0000016173.73733.dc.pdf.md"
    angle_deg=float(np.rad2deg(controls["contact_angle"]))
    assert abs(angle_deg-60)<1e-10 and abs(controls["surface_tension_coefficient"]-.032)<1e-12
    evidence=(baseline/"input.json",baseline/"metrics.json",baseline/"stress_energy.csv",mesh,
              V06/inherited[0],V06/inherited[1],V06/inherited[2],material,flux,source_paper)
    write("MATLAB_V07_INPUTS.json",{
        "coarse_nominal_unperturbed_G01_reference":{
            "separation_m":1e-8,"opening_m":r["COD_max_m"],
            "maximum_displacement_m":r["max_displacement_m"],
            "matrix_max_element_averaged_principal_Pa":float(values["s1"][mat==1].max()),
            "shell_max_element_averaged_principal_Pa":r["shell_max_element_principal_stress_Pa"],
            "cavity_increment_Pa":r["pressure_Pa"],"total_energy_J":r["strain_energy_solid_plus_core_J"]},
        "admitted_fine_window_G_J_m2":read(V06/inherited[0])["stationary_center_window_G_J_m2"],
        "coarse_paired_window_G_J_m2":read(V06/inherited[1])["V04_G_10nm_J_m2"],
        "epoxy_literature_modulus_Pa":[3.3e9,3.4e9,3.5e9],
        "epoxy_literature_Kic_Pa_sqrt_m":[510000,550000,590000],
        "epoxy_literature_tensile_strength_Pa":[35e6,39e6,43e6],
        "poisson_ratio_fixture":.35,"cavity_bulk_modulus_Pa":p["core_bulk_Pa"],
        "candidate_conditional_support_separation_nm":[15,30],
        "conditional_stress_fraction_of_literature_minimum":.25,
        "illustrative_absolute_pressure_Pa":101325.0,"illustrative_planning_screen_min_absolute_pressure_Pa":10000.0,
        "surface_tension_N_m":controls["surface_tension_coefficient"],
        "wall_contact_angle_deg":angle_deg,"local_diagnostic_width_m":[20e-6,10e-6],
        "native_input_sha256":{f.relative_to(HERE.parents[1]).as_posix():sha(f) for f in evidence},
        "literature_source":"https://doi.org/10.1023/B%3AJMSC.0000016173.73733.dc",
        "scope":"Conditional numerical screen. The G01 epoxy and PMMA failure properties and cavity absolute pressure remain uncalibrated."})
    with (HERE/inherited[0]).open("xb") as out:
        out.write((V06/inherited[0]).read_bytes())
    with (HERE/inherited[2]).open("xb") as out:
        out.write((V06/inherited[2]).read_bytes())


if __name__=="__main__":
    main()
