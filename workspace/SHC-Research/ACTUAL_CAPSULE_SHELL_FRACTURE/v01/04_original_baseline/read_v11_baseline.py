"""Independently replay the five accepted V11 Mechanical states and native cohesive rows."""

import csv
from hashlib import file_digest
import json
from pathlib import Path
import re

import numpy as np
from ansys.dpf import core as dpf
from ansys.mapdl import reader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V11 = ROOT / "multiphysics/WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11"
RESULT = V11 / "G01_COHESIVE_WORKBENCH/G01_Cohesive_V11_files/dp0/SYS-1/MECH"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def native_csv(path):
    with path.open(newline="", encoding="utf8") as stream:
        return [{key.strip(): float(value) for key, value in record.items()} for record in csv.DictReader(stream)]


def main():
    native = json.loads((V11 / "G01_COHESIVE_NATIVE_READBACK.json").read_text(encoding="utf8"))
    sources = {}
    for row in native["native_files"]:
        path = V11 / row["path"]
        assert path.stat().st_size == row["bytes"] and digest(path) == row["sha256"]
        sources[path.name] = row["sha256"]
    old = reader.read_binary(RESULT / "file.rst")
    server = dpf.start_local_server(ansys_path="C:/Program Files/ANSYS Inc/v261",
                                    config=dpf.AvailableServerConfigs.InProcessServer, as_global=False)
    model = dpf.Model(str(RESULT / "file.rst"), server=server)
    assert "MKS" in str(model.metadata.result_info.unit_system)
    log = (RESULT / "solve.out").read_text(encoding="utf8", errors="replace")
    assert re.search(r"90\s+211\s+INTER204", log)
    assert re.search(r"3\s+3702\s+HSFLD242", log)
    assert len(re.findall(r"SUBSTEP\s+\d+\s+COMPLETED", log)) == 5
    assert np.allclose(old.time_values, [0.1, 0.325, 0.55, 0.775, 1.0])
    source_load = V11 / "G01_COHESIVE_WORKBENCH/g01_v11_cz_load.inp"
    frozen_plan = json.loads(source_load.with_name("G01_COHESIVE_WORKBENCH_PLAN.json").read_text())
    assert digest(source_load) == frozen_plan["input_sha256"][source_load.name]
    prescribed = [(int(node), float(value)) for node, value in
                  re.findall(r"(?m)^D,(\d+),UY,([\d.Ee+-]+)$", source_load.read_text(encoding="ascii"))]
    top = np.array([node for node, value in prescribed if value == 25e-9])
    bottom = np.array([node for node, value in prescribed if value == -25e-9])
    assert len(top) and len(bottom) and not np.intersect1d(top, bottom).size
    cohesive = native_csv(RESULT / "v11_matrix_czm_results.csv")
    cavity = native_csv(RESULT / "v09_hydro_readback.csv")
    assert len(cohesive) == 1055 and len(cavity) == len(native["states"]) == 5
    assert all(row["raw_damage_energy"] == 0 for row in cohesive)
    rows = []
    for index, (hydro, verified) in enumerate(zip(cavity, native["states"])):
        field = model.results.displacement.on_time_scoping([index+1]).eval()[0]
        order = np.argsort(field.scoping.ids)
        node_ids = np.asarray(field.scoping.ids)[order]
        displacement = field.data[order]
        support_indices = [np.searchsorted(node_ids, support) for support in (top, bottom)]
        assert np.array_equal(node_ids[support_indices[0]], top) and np.array_equal(node_ids[support_indices[1]], bottom)
        upper, lower = [displacement[indices, 1] for indices in support_indices]
        assert np.ptp(upper) < 1e-19 and np.ptp(lower) < 1e-19, (
            index, upper.min(), upper.max(), lower.min(), lower.max(), top[upper.argmax()], bottom[lower.argmin()]
        )
        opening = float(upper.mean() - lower.mean())
        assert abs(opening - 12.5e-9 * index) < 1e-18
        matrix = [row for row in cohesive if int(row["set"]) == index + 1]
        assert [int(row["element"]) for row in matrix] == list(range(109294, 109505))
        rxn, rxn_ids, dof = old.nodal_reaction_forces(index)
        forces = [float(rxn[(dof == 2) & np.isin(rxn_ids, support)].sum()) for support in (top, bottom)]
        p = 101325 + hydro["hdsp_Pa"]
        assert abs(p - verified["conditional_native_absolute_pressure_Pa"]) < 1e-5
        peak = max(row["traction_max_Pa"] for row in matrix)
        assert abs(peak - verified["native_RST_max_element_nodal_normal_traction_Pa"]) <= max(1e-6, abs(peak)*5e-7)
        rows.append({"set": index + 1, "pseudo_time_s": float(old.time_values[index]),
                     "applied_support_separation_m": opening, "top_reaction_N": forces[0], "bottom_reaction_N": forces[1],
                     "matrix_cohesive_peak_normal_traction_Pa": peak, "maximum_raw_cohesive_damage_energy": 0,
                     "cavity_absolute_pressure_Pa_conditional": p, "native_cavity_volume_m3": hydro["current_volume_m3"],
                     "indexed_projected_crack_opening_m": verified["crack_face_sampled_opening_max_m"]})
    with (HERE / "V11_REPLAYED_BASELINE.csv").open("x", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    with (HERE / "V11_BASELINE_REPRODUCTION.json").open("x", encoding="utf8") as stream:
        json.dump({"status": "PASS_ARCHIVED_NATIVE_REPLAY", "hashes_verified": sources, "native_states": 5,
                   "native_epoxy_cohesive_elements": 211, "HSFLD242": 3702, "terminal": rows[-1],
                   "method": "Direct native RST displacement and reactions and native cohesive and cavity field exports. No Mechanical rerun."},
                  stream, indent=2)
    print(rows[-1])


if __name__ == "__main__":
    main()
