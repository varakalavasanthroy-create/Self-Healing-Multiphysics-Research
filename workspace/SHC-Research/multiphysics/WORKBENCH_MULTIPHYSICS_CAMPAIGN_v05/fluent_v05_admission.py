"""Produce V05 integration records from retained native static and A03 evidence."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def relative(path):
    return path.relative_to(HERE).as_posix()


def main(output):
    readback = sorted(HERE.glob("FLUENT_CIRCLE_READBACK*.json"),key=lambda path:path.stat().st_mtime)[-1]
    circle = read(readback)
    compare = []
    for result in circle["results"]:
        case = result["case"]
        compare.append(["Circular-interface pressure jump",case,result["pressure_jump_Pa"],
                        "Pa",result["reference_pressure_jump_Pa"],
                        "Pass" if result["pressure_criterion_pass"] else "Fail"])
        compare.append(["Circular-interface pressure error",case,result["relative_pressure_error"],
                        "relative",.05,"Pass" if result["pressure_criterion_pass"] else "Fail"])
        compare.append(["Circular-interface continuity",case,result["continuity_residual"],
                        "dimensionless",1e-5,"Pass" if result["native_convergence"] else "Fail"])
    continuations = sorted(HERE.glob("A03_CONTINUATION_*/EXECUTION.json"))
    runs = []
    last = 15e-9
    for path in continuations:
        record = read(path)
        last = max(last,record["accepted_provisional_diagnostic_time_s"])
        steps = record["steps"]
        for i,step in enumerate(steps):
            native = step["native"]
            scale = native["time_s"]/1e-9
            compare.append(["A03 terminal continuity",f"Prescribed opening, {scale:g} ns",
                            native["residuals"][0],"dimensionless",1e-5,
                            "Pass" if all(step["gate_screens"].values()) else "Fail"])
        runs.append({"evidence":relative(path),"last_diagnostic_endpoint_s":record["accepted_provisional_diagnostic_time_s"],
                     "terminal_continuity":steps[-1]["native"]["residuals"][0]})
    errors = []
    for pattern in ("A03_CIRCULAR_*/EXECUTION_ERROR.txt","A03_CONTINUATION_*/EXECUTION_ERROR.txt"):
        for path in sorted(HERE.glob(pattern)):
            errors.append({"path":relative(path),"error":path.read_text(encoding="utf-8")})
    transfers = []
    for path in sorted(HERE.glob("A03_CONTINUATION_*/TRANSFER_RECEIPT.json")):
        result = read(path)
        transfers.append({"evidence":relative(path),"outcome":result})
    common_path = HERE/"A03_VENT_COMMON_SUPPORT_DEFECT.json"
    common = read(common_path) if common_path.is_file() else None
    if common:
        compare.append(["A03 vent defect on shared parents","Signed children summed within each original cell",
                        common["fine_conservative_aggregate_common_support_kg_s_per_m"],"kg/s per m",
                        common["coarse_defect_common_parent_support_kg_s_per_m"],"Diagnostic"])
    latest = circle["results"][-1]
    any_pass = any(result["full_diagnostic_pass"] for result in circle["results"][1:])
    status = ("PROVISIONAL_DIAGNOSTIC_EXTENDED" if last > 15e-9
              else "CONTINUATION_REJECTED" if runs else "TRANSFER_UNQUALIFIED")
    verdict = {
        "stage10_summary":("A03 accepted a further diagnostic step. Grid and timestep verification remains pending."
                           if last > 15e-9 else "A03 remains qualified through 15 ns. V05 evidence scopes the capillary correction."),
        "A03":{"status":status,"qualified_time_s":last,"records":runs,
               "qualified_predecessor_s":15e-9,"frozen_continuity":1e-5,"frozen_liquid_closure":.001,
               "restart_transfer_records":transfers,
               "common_parent_defect_evidence":relative(common_path) if common else None,
               "reason":("Prescribed-opening benchmark only. Larger studies depend on stable continuation."
                         if last > 15e-9 else "No admitted endpoint after the unchanged 15 ns checkpoint.")},
        "circle":{"status":"NATIVE_ONE_STEP_SCREEN_PASS" if any_pass else "PRESSURE_ACCURACY_REJECTED",
                  "latest_native_case":latest, "evidence":relative(readback),
                  "passing_cases":[row for row in circle["results"] if row["full_diagnostic_pass"]],
                  "planar_sigma_over_r_reference":True, "frozen_relative_pressure_limit":.05,
                  "scope":"Stationary planar circle at one 1.5 ns endpoint. Passing bulk pressure does not establish local curvature or vent model accuracy."},
        "comparison_rows":compare,
        "native_execution_errors":errors,
    }
    with output.open("x",encoding="utf-8") as stream:
        json.dump(verdict,stream,allow_nan=False,indent=2)
    print(json.dumps(verdict,allow_nan=False,indent=2),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"FLUENT_V05_ADMISSION.json")
    main(parser.parse_args().output)
