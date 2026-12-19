"""Independently pin saved engineering inputs for the MATLAB calculations."""
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from scipy.io import loadmat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03")
NATIVE = HERE.with_name("v20261115_02")
OUTPUT = HERE / "MATLAB_INPUTS.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def prep():
    sources = {}

    def record(path, expected=None):
        value = sha256(path)
        if expected is not None and value != expected:
            raise ValueError(f"Hash mismatch for {path}")
        rel = path.relative_to(ROOT).as_posix()
        sources[rel] = value
        return rel

    levels = []
    for level, attempt in enumerate(("L0_A03", "L1_A01")):
        base = NATIVE / "runs" / "G01_C01_M1" / attempt
        inputs = read_json(base / "input.json")
        execution = read_json(base / "execution.json")
        transfer = read_json(base / "transfer.json")
        metrics = read_json(base / "metrics.json")
        mesh = NATIVE / "meshes" / f"L{level}"
        displacement = record(base / "displacement.csv", execution["outputs"]["displacement.csv"])
        pressure = record(base / "pressure.csv", execution["outputs"]["pressure.csv"])
        rst = record(base / "model.rst", transfer["source_rst_sha256"])
        mat_file = record(mesh / "mesh.mat")
        geom = read_json(mesh / "audit.json")
        fields = ["xyz", "cavity_faces", "cavity_b", "volume_core", "tip_m", "L_m", "crack_pairs"]
        mat = loadmat(mesh / "mesh.mat", variable_names=fields)
        record(mesh / "mesh.npz", inputs["mesh_sha256"])
        with np.load(mesh / "mesh.npz") as primary:
            if not all(np.array_equal(np.squeeze(mat[field]), np.squeeze(primary[field])) for field in fields):
                raise ValueError("MATLAB mesh fields differ from the pinned native mesh")
        if not (inputs["core_bulk_Pa"] == 1.5e9 and np.allclose(
                inputs["global_relative_displacement_m"], [0., 1e-8, 0.], rtol=0., atol=1e-20)):
            raise ValueError("Wrong structural variant")
        deck_path = base / "model.inp"
        record(deck_path, inputs["deck_sha256"])
        head = deck_path.read_text(encoding="utf-8-sig").splitlines()[:50]
        props = {}
        for line in head:
            if match := re.fullmatch(r"MP,(EX|PRXY),(1|2),([0-9.eE+-]+)", line):
                props[match[1] + match[2]] = float(match[3])
        if props != {"EX1": 3.4e9, "PRXY1": .35, "EX2": 3.12e9, "PRXY2": .37}:
            raise ValueError(f"Unexpected archived material definitions: {props}")
        if "TBDATA,1,1.5000000000000000e+09,0,970" not in head:
            raise ValueError("Archived core bulk modulus differs")
        native_p = float(np.loadtxt(base / "pressure.csv"))
        if not np.isclose(native_p, metrics["pressure_Pa"], rtol=0., atol=1e-10):
            raise ValueError("Native pressure and archive metrics differ")
        levels.append(dict(
            level=level, attempt=attempt, mesh=mat_file, native_displacement=displacement,
            native_pressure=pressure, native_result=rst, material=props, core_bulk_Pa=inputs["core_bulk_Pa"],
            diameter_m=geom["diameter_m"], thickness_m=geom["thickness_m"],
            ligament_m=geom["tip_to_capsule_m"], native_pressure_Pa=native_p,
            native_peak_crack_opening_m=metrics["COD_max_m"],
            native_energy_J=metrics["strain_energy_solid_plus_core_J"],
            boundary_opening_m=inputs["global_relative_displacement_m"][1],
        ))
    case = (ROOT / "MICROCAPSULE_REAL_ANSYS_SIMULATION" / "remaining_stages_validation" /
            "v20261116_04" / "07_numerical_verification" / "three_grid_native_study" /
            "08_fluent_cases" / "CFD01_L1_A03")
    execution = read_json(case / "execution.json")
    settings = read_json(case / "setup.json")
    geom = execution["geometry"]
    forces = settings["models"]["multiphase"]["phase_interaction"]["forces"]
    fluids = settings["materials"]["fluid"]
    flow = read_json(PRIOR / "A03_LOCAL_BALANCE_SUMMARY.json")
    admitted = read_json(PRIOR / "CFD_STEP_ADMISSION.json")
    if admitted["last_qualified_time_s"] != 15e-9 or geom["coupling"] != "NONE":
        raise ValueError("A03 is not the intended independently prescribed 15 ns study")
    vent = re.search(r"additional prescribed ([0-9.]+)um-wide", geom["gas_replacement"], re.IGNORECASE)
    if vent is None:
        raise ValueError("Missing prescribed vent dimension")
    a03 = dict(
        time_s=admitted["last_qualified_time_s"], aperture_m=geom["aperture_m"],
        vent_aperture_m=float(vent[1])*1e-6, radius_m=geom["Ri_m"],
        width_m=geom["equivalent_depth_m"], origin="A03 independently prescribed open CFD geometry",
        source_air_density_kg_m3=fluids["air"]["density"]["value"],
        liquid_density_kg_m3=fluids["parameterized-healing-liquid"]["density"]["value"],
        liquid_dynamic_viscosity_Pa_s=fluids["parameterized-healing-liquid"]["viscosity"]["value"],
        surface_tension_N_m=forces["surface_tension"][0]["ppt_constant"],
        contact_angle_rad=execution["native_angle_with_units"][0],
        neck_length_m=geom["Ro_m"]-geom["crack_paths_m"][0][0],
        crack_length_m=geom["crack_paths_m"][-1][0]-geom["Ro_m"],
        initial_volume_m3=execution["initial_liquid_m3"],
        max_speed_diagnostic_m_s=flow["comparisons"][0]["max_speed_m_s"],
        max_speed_scope="V03 original failed 16.5 ns step. Scale indicator only.",
    )
    for path in (
        case / "execution.json", case / "setup.json", PRIOR / "MATLAB_MODE_I.json",
        PRIOR / "A03_LOCAL_BALANCE_SUMMARY.json", PRIOR / "CFD_STEP_ADMISSION.json",
        PRIOR / "FRACTURE_3D_OPEN_REFERENCE" / "MATCHED_AREA_AND_ENERGY.csv",
        PRIOR / "FRACTURE_3D_OPEN_REFERENCE" / "PREDECLARED_PLAN.json",
    ):
        record(path)
    with OUTPUT.open("x", encoding="utf-8") as stream:
        json.dump(dict(levels=levels, a03=a03, input_sha256=sources), stream, indent=2, allow_nan=False)
    print(f"Pinned {len(sources)} artifacts and checked MATLAB/native numerical mesh parity on L0 and L1.")


if __name__ == "__main__":
    prep()
