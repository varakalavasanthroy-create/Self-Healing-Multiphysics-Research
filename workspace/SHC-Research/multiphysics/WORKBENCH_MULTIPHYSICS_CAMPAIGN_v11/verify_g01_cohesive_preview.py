"""Check the V11 Mechanical preflight against frozen native mesh, law, cavity and loads."""

import argparse
import importlib.util
import json
from pathlib import Path
from uuid import UUID

import numpy as np

from audit_g01_cohesive_topology import HERE, PREVIOUS
from prepare_g01_cohesive_workbench import WORK, digest

V08 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v08")
BASE_CHECK = importlib.util.spec_from_file_location("verify_v08_deck", V08 / "verify_mechanical_v08_deck.py")
old = importlib.util.module_from_spec(BASE_CHECK)
BASE_CHECK.loader.exec_module(old)


def normalized(path):
    return [line for line in old.lines(path.read_bytes()) if line]


def verify(preview, fixture=None):
    plan = json.loads((WORK / "G01_COHESIVE_WORKBENCH_PLAN.json").read_text(encoding="utf8"))
    v10 = json.loads((PREVIOUS / "MECHANICAL_V10_PRE_SOLVE_RECEIPT.json").read_text(encoding="utf8"))
    baseline = PREVIOUS / v10["deck"]
    assert digest(baseline) == v10["mechanical_deck_sha256"]
    candidate_raw, previous_raw = normalized(preview), normalized(baseline)
    n, e = old.mechanical_blocks(candidate_raw)
    n0, e0 = old.mechanical_blocks(previous_raw)
    assert n == n0 and e == e0 and len(n) == 155241 and len(e) == 105591
    def material_commands(lines):
        material_ids = {}
        physical = []
        for line in lines:
            if line.startswith("MP,UVID,"):
                _, _, number, label = line.split(",")
                assert number not in material_ids
                material_ids[number] = str(UUID(label))
            elif line.startswith(("MP,", "MPDATA,", "MPTEMP,")):
                physical.append(line)
        return material_ids, physical

    candidate_ids, candidate_mp = material_commands(candidate_raw)
    previous_ids, previous_mp = material_commands(previous_raw)
    assert candidate_ids.keys() == previous_ids.keys() == {"1", "2"}
    assert candidate_mp == previous_mp
    assert sum(x.startswith("TBPT,,") for x in candidate_raw) == 82
    assert candidate_raw.count("SOLVE") == 2
    for filename, expected in plan["input_sha256"].items():
        source = WORK / filename
        assert digest(source) == expected
        snippet = normalized(source)
        start = candidate_raw.index(snippet[0])
        if candidate_raw[start:start + len(snippet)] != snippet:
            # FINISH is present in earlier Workbench sections. Search all exact occurrences.
            starts = [i for i, line in enumerate(candidate_raw) if line == snippet[0]]
            assert any(candidate_raw[i:i+len(snippet)] == snippet for i in starts), filename
    assert candidate_raw.count("ET,90,INTER204") == 1
    assert candidate_raw.count("ESURF,155242") == 1
    assert candidate_raw.index("ESURF,155242") < candidate_raw.index("ET,90,INTER204") < candidate_raw.index("SOLVE")
    upper = [line for line in candidate_raw if line.startswith("EMODIF,")]
    assert len(upper) == 2 * 1138 and all(int(line.split(",")[2]) in (-1,-9) for line in upper)
    assert all(e[int(value.split(",")[1])][0] == 1 for value in upper)
    assert sum(line.startswith("CP,NEXT,") for line in candidate_raw) == 639
    fixture_pin = None
    fixture_record = None
    if fixture is not None:
        fixture = fixture.resolve(strict=True)
        fixture_record = fixture.relative_to(HERE)
        assert fixture.name == "INTER204_NATIVE_LAW_VERIFICATION.json"
        evidence = json.loads(fixture.read_text(encoding="utf8"))
        assert evidence["status"] == "PASS_NATIVE_ELEMENT_CONSTITUTIVE_FIXTURE"
        specimen_plan = json.loads((fixture.parent / "INTER204_VERIFICATION_PLAN.json").read_text(encoding="utf8"))
        law = json.loads((HERE / "G01_COHESIVE_TOPOLOGY.json").read_text(encoding="utf8"))["native_C1_to_C5"]
        assert np.isclose(specimen_plan["conditional_normal_traction_Pa"], law[0], rtol=1e-12)
        assert np.isclose(specimen_plan["final_opening_m"], law[1], rtol=1e-12)
        assert np.isclose(specimen_plan["initial_to_final_opening_ratio"], law[-1], rtol=1e-12)
        fixture_pin = digest(fixture)
    receipt = {
        "status": "PASS",
        "mechanical_deck_sha256": digest(preview),
        "deck": preview.name,
        "solid_nodes": len(n),
        "solid_elements": len(e),
        "verified_constitutive": fixture_pin is not None,
        "fixture_verification_campaign_path": fixture_record.as_posix() if fixture_record else None,
        "fixture_verification_sha256": fixture_pin,
        "preserved_PV_rows": 82,
        "projected_untouched_pmma_elements": 11466,
        "expected_cavity_elements": 3702,
        "expected_matrix_inter204_elements": 211,
        "regenerated_Engineering_Data_UUIDs": candidate_ids != previous_ids,
        "physical_material_records_equal_to_V10": True,
    }
    return receipt


def verify_offline_overlay():
    baseline = PREVIOUS / "g01_v10_pv_reference.inp"
    modified = WORK / "g01_v11_cz_reference.inp"
    insertion = (HERE / "G01_COHESIVE_INTERFACE.inp").read_text(encoding="ascii")
    assert modified.read_text(encoding="ascii").replace(insertion, "") == baseline.read_text(encoding="ascii")
    assert digest(WORK / "g01_v11_cz_load.inp") == digest(PREVIOUS / "g01_v10_pv_load.inp")
    topo = json.loads((HERE / "G01_COHESIVE_TOPOLOGY.json").read_text(encoding="utf8"))
    assert topo["cohesive_elements"] == 211 and topo["shell_remapped"] == 0
    # Every duplicate coordinate and same-node rim relation matches the independently extracted plane.
    lines = normalized(HERE / "G01_COHESIVE_INTERFACE.inp")
    triples = [line.split(",") for line in lines if line.startswith("CP,NEXT,")]
    assert len(triples) == 639
    rim = {(int(line[3]), int(line[4])): [] for line in triples}
    for line in triples:
        rim[(int(line[3]), int(line[4]))].append(line[2])
    assert len(rim) == 213 and all(ordered == ["UX", "UY", "UZ"] for ordered in rim.values())
    m = np.loadtxt(HERE / "G01_COHESIVE_FACETS.csv", delimiter=",", skiprows=1)
    assert np.isclose(m[:, 3].sum(), 7.947638092376112e-10, rtol=1e-12)
    assert set(m[:, 4:10].astype(int).ravel()).isdisjoint(m[:, 10:16].astype(int).ravel())
    print("PASS: V11 overlay is the only physical input change to the verified V10 solid and cavity setup.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preview", type=Path)
    cli.add_argument("--require-fixture", action="store_true")
    cli.add_argument("--fixture", type=Path)
    args = cli.parse_args()
    if args.preview is None:
        assert not args.require_fixture and args.fixture is None
        verify_offline_overlay()
    else:
        fixture = args.fixture
        if args.require_fixture and fixture is None:
            fixture = HERE / "INTER204_VERIFICATION_02/INTER204_NATIVE_LAW_VERIFICATION.json"
        report = verify(args.preview, fixture)
        name = "G01_MECHANICAL_PRE_SOLVE_RECEIPT.json" if fixture else "G01_MECHANICAL_PREVIEW_RECEIPT.json"
        with (WORK / name).open("x", encoding="utf8") as stream:
            json.dump(report, stream, indent=2)
        print(json.dumps(report, indent=2))
