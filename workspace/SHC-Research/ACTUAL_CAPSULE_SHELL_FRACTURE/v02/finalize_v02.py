"""Index immutable native output and emit a strict machine-readable decision."""

from hashlib import file_digest
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
RETRY = HERE / "retry_inward"
MECH = Path("Sealed_Blind_Slit_files/dp0/SYS-1/MECH")


def record(path):
    with path.open("rb") as stream:
        return {"path": path.relative_to(HERE).as_posix(), "bytes": path.stat().st_size,
                "sha256": file_digest(stream,"sha256").hexdigest()}


def main():
    initial = HERE / MECH / "solve.out"
    retry = RETRY / MECH / "solve.out"
    assert "is negative or zero.  This is not allowed." in initial.read_text(errors="replace")
    assert "RUN COMPLETED" in retry.read_text(errors="replace")
    raw = RETRY / "NATIVE_CAVITY_VERIFICATION.json"
    verification = json.loads(raw.read_text())
    measurements = verification["metrics"]
    assert measurements["relative_native_mass_drift"] == float("inf")
    measurements["relative_native_mass_drift"] = None
    assert verification["status"] == "FAILED_FIXED_TOPOLOGY"
    assert [c for c, v in verification["checks"].items() if not v] == [
        "relative_native_mass_drift", "delta_volume_relative_error_vs_exact_max_abs_delta"]
    verification["failed_or_unobservable"] = {
        "relative_native_mass_drift": "UNOBSERVABLE_ZERO_RECORDED_NATIVE_MASS",
        "delta_volume_relative_error_vs_exact_max_abs_delta": "FAIL_REPORTED_VOLUME_PRECISION_INSUFFICIENT",
    }
    del verification["native_results"]
    verification["recorded_zero_native_boundary_mass_flow_kg_s_is_not_a_measurement_of_stored_mass"] = True
    verification["historical_or_downstream_gate_changes"] = []
    paths = [HERE / x for x in ("FROZEN_NATIVE_ACCEPTANCE.json", "MECHANICAL_FINAL_PREVIEW.dat",
                               "MECHANICAL_NATIVE_SOLVE.log", "V11_NATIVE_HSFLD_ORIENTATION.json",
                               "NATIVE_VOLUME_MASS_DIAGNOSTIC.json")]
    paths += [HERE / MECH / n for n in ("solve.out","file0.err","ds.dat")]
    paths += [RETRY / n for n in ("FROZEN_NATIVE_ACCEPTANCE.json","MECHANICAL_PRE_SOLVE_RECEIPT.json",
                                  "MECHANICAL_FINAL_PREVIEW.dat","MECHANICAL_NATIVE_SOLVE.log",
                                  "WORKBENCH_NATIVE_EXECUTION.log","Sealed_Blind_Slit.wbpj","Sealed_Blind_Slit.wbpz",
                                  "NATIVE_CAVITY_PRESSURE_WORK_COMPARISON.csv","NATIVE_CAVITY_VERIFICATION.json")]
    paths += [RETRY / MECH / n for n in ("solve.out","file0.err","ds.dat","file.rst","sealed_slit_native.csv")]
    verification["native_evidence"] = [record(path) for path in paths]
    with (HERE / "NATIVE_SEALED_SLIT_DECISION.json").open("x", encoding="utf8") as stream:
        json.dump(verification, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("Indexed {} files and preserved two original non-passing checks.".format(len(paths)))


if __name__ == "__main__":
    main()
