"""Independent central interaction-integral and bubble surface-energy sensitivity."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"MATERIAL_FRACTURE"))
from g01_mode_i_interaction_integral import analytic_tests, evaluate
from g01_partial_fill_basis_v09 import (
    CORE, GAS, LOAD, P0, SEPARATIONS_M, STAGE, V08, file_record, read_basis,
)


def central_k(previous, current):
    analytic = analytic_tests()
    results = []
    for l, (base, result) in enumerate(zip(previous["levels"], current["mesh"])):
        mesh_path = STAGE / "meshes" / f"L{l}" / "mesh.npz"
        mesh_record = file_record(mesh_path)
        assert mesh_record in result["source_records"]
        with np.load(mesh_path) as mesh:
            n = len(mesh["xyz"])
        archived = STAGE / "condensed_results" / f"L{l}_A01" / "solution.npz"
        with np.load(archived) as solution:
            d, *_ = read_basis(l, "displacement", mesh_record["sha256"], n, solution)
            p, _, _, _, p_basis, _ = read_basis(l, "pressure", mesh_record["sha256"], n, solution)

        terminal = result["states"][-1]
        assert terminal["continuum_gap_certificate"]
        displacement = terminal["separation_m"]/LOAD*d + terminal["pressure_increment_Pa"]/p_basis*p
        candidates = ((3.5, 0., 25.), (5.25, 0., 25.))
        rows, audit = evaluate(l, base, {}, actual_u_override=displacement, profiles_um=candidates)
        for row in rows:
            row.pop("V08_discrete_q_total_J_J_m2")
            if row["radius_um"] == 5.25:
                row["discrete_q_total_J_J_m2"] = terminal["central_window_G_J_m2"]
            else:
                row["discrete_q_total_J_J_m2"] = None
            row.update(audit)
        results.extend(rows)
    return analytic, results


def bubble_predictions(model, sigma):
    """Spherical isothermal air pocket with a prescribed surface tension."""
    v0 = model["initial_volume_m3"]
    c_free = model["free_volume_strain_per_reference_load"]
    c_el = model["normalized_shell_and_matrix_volume_compliance_per_Pa"]
    r0 = (3*GAS*v0/(4*np.pi))**(1/3)

    def pressures(vg_fraction):
        radius = (3*vg_fraction*v0/(4*np.pi))**(1/3)
        gas_abs = (P0 + 2*sigma/r0)*GAS/vg_fraction
        return gas_abs - 2*sigma/radius, gas_abs, radius

    rows = []
    for state in model["states"]:
        ratio = state["separation_m"]/LOAD
        def res(vg_fraction):
            p_liq, _, _ = pressures(vg_fraction)
            gauge = p_liq-P0
            return ((vg_fraction-GAS) + (1-GAS)*np.expm1(-gauge/CORE)
                    - (ratio*c_free + c_el*gauge))

        q = GAS if ratio == 0 else brentq(res, GAS*0.99, GAS+2*ratio*c_free, xtol=1e-16, rtol=1e-14)
        p_liq, p_gas, rad = pressures(q)
        assert min(p_liq, p_gas, rad) > 0
        assert abs(res(q)) < 1e-13
        if sigma == 0.0:
            np.testing.assert_allclose(p_liq,state["pressure_absolute_Pa"],rtol=5e-10)
        rows.append({"separation_m":state["separation_m"],"sigma_N_m":sigma,
                     "liquid_absolute_Pa":p_liq,"air_absolute_Pa":p_gas,
                     "gas_radius_m":rad,"laplace_pressure_Pa":p_gas-p_liq,
                     "signed_change_relative_to_common_pressure_Pa":p_liq-state["pressure_absolute_Pa"],
                     "relative_volume_residual":abs(res(q))})
    return rows


def main():
    primary_path = V08/"G01_L2_LOCAL_FRACTURE.json"
    response_path = HERE/"G01_PARTIAL_FILL_BASIS_RESULTS.json"
    primary = json.loads(primary_path.read_text(encoding="utf8"))
    response = json.loads(response_path.read_text(encoding="utf8"))
    tests, integral = central_k(primary,response)
    capillary = [row for sigma in (0.,0.016,0.032,0.048)
                 for row in bubble_predictions(response["mesh"][0],sigma)]
    source = HERE/"MATERIAL_FRACTURE/g01_mode_i_interaction_integral.py"
    record = {
        "scope": (
            "Stationary 50 nm conditional partial-fill case. Mode-I interaction measures weighted "
            "crack-front intensity on retained epoxy windows. The alternative bubble calculation "
            "adds a sensitivity to curvature for an isolated spherical pocket at fixed gas mass. "
            "Surface tensions are illustrative and use the Fluent fixture's 0.032 N/m only as "
            "a center value. No G01 surface tension, interface geometry, filling, phase "
            "transition or crack propagation is inferred."
        ),
        "sources":[file_record(path) for path in (primary_path,response_path,source,Path(__file__))],
        "self_tests": tests, "conditional_partial_fill_interaction": integral,
        "spherical_bubble_sensitivity_L0": capillary,
    }
    with (HERE/"G01_PARTIAL_FILL_BASIS_EXTENSIONS.json").open("x",encoding="utf8") as f:
        json.dump(record, f, indent=2, allow_nan=False)
        f.write("\n")
    for name, rows in (("INTERACTION", integral), ("BUBBLE", capillary)):
        with (HERE/f"G01_PARTIAL_FILL_BASIS_{name}.csv").open("x",encoding="utf8",newline="") as f:
            keys = list(dict.fromkeys(key for row in rows for key in row))
            writer = csv.DictWriter(f,fieldnames=keys)
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps({"last_interaction":integral[-1],"last_bubble":capillary[-1]},indent=2))


if __name__=="__main__":
    main()