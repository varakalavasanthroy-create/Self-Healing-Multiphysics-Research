"""Read-only cross-check of the preserved native records before integration."""
import csv
import hashlib
import importlib.util
import json
from math import isclose, sqrt
from pathlib import Path
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v01")
INTEGRATION = HERE.with_name("toolchain_integration_20261116_01")


def json_at(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def digest(stream):
    identity = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        identity.update(block)
    return identity.hexdigest()


def sha(path):
    with path.open("rb") as stream:
        return digest(stream)


def check_close(observed, reported):
    if not isclose(observed, reported, rel_tol=1e-10, abs_tol=1e-15):
        raise ValueError(f"Independent check disagrees with saved result: {observed} vs {reported}")


def report_fluent(folder):
    inventory = rows(folder/"step_inventory.csv")
    settings = json_at(folder/"probe_plan.json")
    receipt = json_at(folder/"PROBE_RESULT.json")
    accepted = [row for row in inventory if row["solver_converged"] == "True"]
    assert len(accepted)-1 == receipt["accepted_steps"]
    assert accepted == inventory[:len(accepted)]
    check_close(float(accepted[-1]["actual_time_s"]), receipt["accepted_time_s"])
    transcript = (folder/"probe_native.trn").read_text(errors="replace")
    residual_rows = re.findall(
        r"^\s*\d+\s+(\d+\.\d+e[+-]\d+)\s+\d+\.\d+e[+-]\d+\s+\d+\.\d+e[+-]\d+\s+\d+:\d+:\d+\s+\d+\s*$",
        transcript, re.M,
    )
    if len(accepted) < len(inventory):
        assert float(residual_rows[-1]) > settings["continuity_limit"]
    initial = float(inventory[0]["total_liquid_m3"])
    final = accepted[-1]
    return dict(
        **receipt, time_step_s=settings["dt_s"],
        terminal_continuity=float(residual_rows[-1]),
        outlet_reverse_flow_on_last_reported_faces=int(
            re.findall(r"Reversed flow on (\d+) faces of pressure-outlet 6", transcript)[-1]
        ),
        last_attempt_time_s=float(inventory[-1]["actual_time_s"]),
        accepted_liquid_inventory_relative_change=(float(final["total_liquid_m3"])-initial)/initial,
        accepted_crack_liquid_m3=float(final["crack_liquid_m3"]),
        source=folder.relative_to(HERE).as_posix()+"/probe_native.trn",
    )


def verify():
    registry = rows(OLD/"UPDATED_240_CASE_REGISTRY.csv")
    canonical = {f"G{g:02}_C{c:02}_M{m}" for g in range(1, 13) for c in range(1, 6) for m in range(1, 5)}
    assert len(registry) == 240 and {row["case_id"] for row in registry} == canonical
    assert {row["case_id"] for row in registry if row["solved"] == "True"} == {
        f"G01_C01_M{m}" for m in range(1, 5)
    }
    assert all(row["CFD_admitted"] == "False" and row["fracture_admitted"] == "False" for row in registry)

    material_check = json_at(HERE/"MATLAB_REFERENCE_RESULTS.json")
    prism = json_at(HERE/"PRISM_V02_NUMERICAL_RESULTS.json")
    hertz = json_at(HERE/"HERTZ_V02_NUMERICAL_RESULTS.json")
    native_prism = rows(HERE/"PRISM_POSITIVE_NATIVE_CONTACT.csv")
    prism_error = sqrt(sum(float(r["support_area_m2"])*(float(r["paired_nm"])-float(r["ref_nm"]))**2 for r in native_prism)
                       /sum(float(r["support_area_m2"])*float(r["ref_nm"])**2 for r in native_prism))
    check_close(prism_error, prism["opening_error_relative"])
    assert len(native_prism) == 342 and all(float(r["force_N"]) == 0 and float(r["paired_nm"]) > 0 for r in native_prism)
    hertz_trace = rows(HERE/"HERTZ_NATIVE_CONTACT_TRACE.csv")
    force = sum(float(r["pressure_MPa"])*float(r["projected_area_mm2"]) for r in hertz_trace)
    check_close(force, hertz["integrated_pressure_force_N"])
    pressure_error = sqrt(sum(float(r["projected_area_mm2"])*(float(r["pressure_MPa"])-float(r["reference_pressure_MPa"]))**2 for r in hertz_trace)
                          /sum(float(r["projected_area_mm2"])*float(r["reference_pressure_MPa"])**2 for r in hertz_trace))
    check_close(pressure_error, hertz["pressure_vs_reference_weighted_L2"])
    slit = material_check["matchedSinglePhaseSlit"]
    check_close(abs(slit["nativeMassFlow_kg_s_per_m"]/slit["analyticalMassFlow_kg_s_per_m"]-1), slit["relativeFlowDifference"])

    archive = HERE/"Stage6_Workbench_V02_Final.wbpz"
    with ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        assert "Stage6_Workbench_V02.wbpj" in bundle.namelist()
        for record in (prism, hertz):
            identity = sha(HERE/record["rst"])
            assert identity == record["rst_sha256"]
            with bundle.open(record["rst"]) as stream:
                assert digest(stream) == identity

    a02 = json_at(HERE/"FLUENT_A02_NATIVE_REOPEN/FLUENT_REOPEN_RESULT.json")
    for kind in ("cas", "dat"):
        src = ROOT/f"MICROCAPSULE_REAL_ANSYS_SIMULATION/08_fluent_cases/CFD01_L1_A02/final.{kind}.h5"
        assert sha(src) == a02["source_sha256"][src.name]["sha256"]
        assert sha(HERE/f"FLUENT_A02_NATIVE_REOPEN/A02_reopened.{kind}.h5") == sha(src)
    g01 = json_at(OLD/"G01_NATIVE_MECHANICAL_READBACK_FINAL.json")
    assert sha(ROOT/g01["source"]) == g01["sha256"] and not g01["archived_core_connected"]

    spec = importlib.util.spec_from_file_location("existing_dry_run", INTEGRATION/"research_workflow/run_dry.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    workflow = module.evaluate()
    assert workflow["contact"]["outcome"] == "REJECTED"

    return dict(registry_sha256=sha(OLD/"UPDATED_240_CASE_REGISTRY.csv"),
                registry_count=len(registry),
                prism_opening_error_relative=prism_error,
                hertz_pressure_error_relative=pressure_error,
                hertz_integrated_force_N=force,
                workbench_archive_sha256=sha(archive),
                both_new_restart_results_verified_in_archive=True,
                preserved_G01_rst_sha256=g01["sha256"],
                pressure_amg=report_fluent(HERE/"FLUENT_PRESSURE_AMG_PROBE"),
                half_step=report_fluent(HERE/"FLUENT_PRESSURE_HALF_STEP_RESTART"),
                existing_workflow_evaluation=workflow)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
