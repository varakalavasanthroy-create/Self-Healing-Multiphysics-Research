"""Record actual software checks; synthetic fixtures never become real observations."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def main():
    started = datetime.now(timezone.utc).isoformat()
    cases = [
        ("synthetic_regression", ["-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-v"], 0),
        ("empty_csv_contracts", [str(ROOT / "validate_measurements.py"), str(ROOT / "templates"), "--check-templates"], 0),
        ("empty_json_contracts", [str(ROOT / "validate_measurements.py"), str(ROOT / "templates/measurement_package.json"), "--check-templates"], 0),
        ("reject_open_as_real_data", [str(ROOT / "validate_measurements.py"), str(ROOT / "templates"), "--stage", "rupture"], 1),
    ]
    execution = ROOT / "execution"
    execution.mkdir(exist_ok=True)
    records = []
    for name, args, expected in cases:
        before = time.perf_counter()
        result = subprocess.run([sys.executable] + args, cwd=ROOT, text=True, capture_output=True, encoding="utf-8")
        stdout_path, stderr_path = execution / (name + ".stdout.txt"), execution / (name + ".stderr.txt")
        stdout_path.write_text(result.stdout, encoding="utf-8")
        stderr_path.write_text(result.stderr, encoding="utf-8")
        records.append({"name": name, "command": [sys.executable] + args, "exit_code": result.returncode,
                        "expected_exit_code": expected, "passed": result.returncode == expected,
                        "elapsed_seconds": time.perf_counter() - before,
                        "stdout_path": str(stdout_path.relative_to(ROOT)), "stderr_path": str(stderr_path.relative_to(ROOT))})
    sources = [ROOT / "build_templates.py", ROOT / "validate_measurements.py", ROOT / "run_checks.py",
               ROOT / "tests/test_validate_measurements.py"]
    record = {
        "started_utc": started, "completed_utc": datetime.now(timezone.utc).isoformat(),
        "python_executable": sys.executable, "python_version": sys.version,
        "origin": "ACTUAL_SOFTWARE_EXECUTION_ON_SYNTHETIC_FIXTURES_AND_EMPTY_CONTRACTS",
        "material_observations_generated": 0, "target_formulation_status": "OPEN",
        "scientific_validation_status": "NOT_VALIDATED", "MATLAB_run": False,
        "ANSYS_Mechanical_run": False, "ANSYS_Fluent_run": False,
        "checks": records, "software_checks_passed": all(item["passed"] for item in records),
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
    }
    (execution / "execution_record.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0 if record["software_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
