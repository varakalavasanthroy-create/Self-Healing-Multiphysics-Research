"""Check archived target intake and calculate a conditional G01 cure heat inventory."""

import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ENHANCEMENT = ROOT / "models/analytical-v1/engineering_enhancement"
LAB = ENHANCEMENT / "priority_validation/calibration_experiments"
V11 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v11")
NATIVE = V11 / "G01_COHESIVE_NATIVE_READBACK.json"
DSC_SOURCE = "https://www.ideals.illinois.edu/items/292/bitstreams/2107/data.pdf"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pin(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path.read_bytes()).hexdigest()}


def validate_template(mode):
    command = [sys.executable, "-B", str(LAB / "validate_measurements.py"), str(LAB / "templates"), *mode]
    proc = subprocess.run(command, check=False, capture_output=True, text=True, encoding="utf-8")
    return proc.returncode, json.loads(proc.stdout)


def main():
    source = LAB / "templates/measurement_package.json"
    phase = ENHANCEMENT / "phase11_calibration/PHASE11_STATUS.json"
    formulation = ENHANCEMENT / "framework/formulation/open_formulation.json"
    old = load(source)
    assert old["provenance"] == "UNMEASURED_TEMPLATE"
    assert old["formulation"]["status"] == "OPEN"
    counts = {key: len(rows) for key, rows in old["tables"].items()}
    assert len(counts) == 10 and set(counts.values()) == {0}
    assert load(formulation)["status"] == "OPEN_TARGET_FORMULATION"
    assert load(phase)["new_experimental_observations"] == 0
    template_exit, template_report = validate_template(["--check-templates"])
    assert template_exit == 0 and not template_report["errors"]
    stage_reports = {}
    for stage in ("rupture", "release", "cure", "fracture"):
        ret, result = validate_template(["--stage", stage])
        assert ret == 1 and result["errors"]
        stage_reports[stage] = {"exit_code": ret, "report": result}
    record = LAB / "templates/formulation_evidence.csv"
    with record.open(encoding="utf-8-sig", newline="") as stream:
        requirements = list(csv.DictReader(stream))
    assert len(requirements) == 9 and {r["status"] for r in requirements} == {"OPEN"}

    native = load(NATIVE)
    mass = [s["native_cavity_mass_kg"] for s in native["states"]]
    assert len(mass) == 5 and all(math.isfinite(m) and m > 0 for m in mass) and len(set(mass)) == 1
    enthalpy = 461_000.0  # 461 J/g from the primary experiments, converted to J/kg.
    reported_spread = 14_100.0
    theoretical = mass[-1] * enthalpy
    assert math.isclose(theoretical, mass[-1] * 1000 * 461, rel_tol=1e-15)
    data = {
        "qualification": "CONDITIONAL_HEAT_INVENTORY_SCREEN_TARGET_CURE_AND_RECOVERY_NOT_ADMITTED",
        "case": "G01_C01_M1",
        "source_pins": [pin(path) for path in (source, phase, formulation, record, NATIVE, LAB / "validate_measurements.py")],
        "target_intake": {
            "check_templates_exit_code": template_exit,
            "check_templates_result": template_report,
            "observation_table_rows": counts,
            "open_evidence_requirements": [r["evidence_id"] for r in requirements],
            "actual_import_attempts": stage_reports,
        },
        "screen": {
            "native_retained_cavity_mass_kg": mass[-1],
            "cavity_mass_unchanged_in_five_saved_states": True,
            "comparator": "Kessler and White, J. Polym. Sci. A 40, 2373–2383 (2002), Table 2",
            "comparator_doi": "10.1002/pola.10317",
            "primary_source": DSC_SOURCE,
            "measured_heat_J_per_kg_sample": enthalpy,
            "reported_heat_spread_J_per_kg_sample": reported_spread,
            "conditional_full_core_conversion_energy_J": theoretical,
            "propagated_cited_spread_only_J": mass[-1] * reported_spread,
            "limits": [
                "The model's retained cavity mass is used as hypothetical mass of comparator mixture.",
                "The core stays confined at all five saved G01 states. The screening energy requires access to the full inventory and complete reaction.",
                "Chemical identity, catalyst activity, released fraction, dwell time, heat losses and material uncertainty are undetermined.",
                "Heat inventory provides neither kinetic parameters nor recovered fracture energy, thermal rise or strength.",
            ],
        },
    }
    with (HERE / "TARGET_INTAKE_AND_CURE_ENERGY_SCREEN.json").open("x", encoding="utf8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
    print(json.dumps({
        "open_formulation_requirements": len(requirements),
        "target_table_rows": sum(counts.values()),
        "unmeasured_intake_rejected": list(stage_reports),
        "conditional_full_core_reaction_heat_mJ": 1000 * theoretical,
        "cited_comparator_spread_only_mJ": 1000 * mass[-1] * reported_spread,
    }, indent=2))


if __name__ == "__main__":
    main()
