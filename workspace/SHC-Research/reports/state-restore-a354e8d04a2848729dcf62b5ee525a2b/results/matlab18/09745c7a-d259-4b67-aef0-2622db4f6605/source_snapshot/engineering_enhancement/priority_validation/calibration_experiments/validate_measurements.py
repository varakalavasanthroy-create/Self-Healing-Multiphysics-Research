"""Check data provenance, units and import contracts; never validate material physics.

Empty: python validate_measurements.py templates --check-templates
Real: python validate_measurements.py DATA --stage rupture --report REPORT.json
JSON: use measurement_package.json instead of DATA; evidence CSV stays adjacent.
Exit zero means structurally acceptable only, never scientific validation.
"""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re

from build_templates import EVIDENCE, FORM_PROPERTIES, TABLES, UNITS, obj

FRACTIONS = {"heat_conversion", "romp_conversion", "network_conversion", "active_fraction", "bonded_area_fraction"}
SIGNED = {"KI", "KII", "KIII", "force", "displacement", "torque", "rotation", "heat_flow",
          "front_coordinate", "sliding_displacement", "normal_gap"}
REQUIRED = {
    "geometry": {"outer_radius", "inner_radius", "shell_thickness", "temperature"},
    "rupture": {"outer_radius", "inner_radius", "shell_thickness", "force", "displacement", "loading_rate", "temperature"},
    "release": {"neck_radius", "neck_length", "normal_gap", "front_position", "temperature", "gas_absolute_pressure",
                "initial_mass", "reservoir_mass", "neck_mass", "crack_mass", "external_loss_mass", "cumulative_in_mass", "cumulative_out_mass"},
    "cure": {"temperature", "active_catalyst_concentration"},
    "fracture": {"crack_length", "front_coordinate", "KI", "KII", "KIII", "GI", "GII", "GIII", "Gtotal",
                 "elastic_modulus", "normal_contact_force", "bonded_area_fraction", "temperature"},
}
EVIDENCE_HEADER = ["evidence_id", "requirement", "status", "proposed_method", "required_deliverable",
                   "raw_data_path", "raw_sha256", "reviewer", "review_date_utc"]


def strict_json(path):
    def invalid(value):
        raise ValueError("Non-finite JSON number: " + value)
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_constant=invalid)


def schema_errors(value, schema, location):
    """Check the exact JSON-schema vocabulary emitted by build_templates.py."""
    errors = []
    if "anyOf" in schema:
        if all(schema_errors(value, choice, location) for choice in schema["anyOf"]):
            errors.append(location + ": does not match any permitted type/value")
        return errors
    if "const" in schema and value != schema["const"]:
        errors.append(location + ": unexpected constant")
    kind = schema.get("type")
    valid = {"null": value is None, "string": isinstance(value, str),
             "number": isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value),
             "object": isinstance(value, dict), "array": isinstance(value, list)}
    if kind and not valid.get(kind, False):
        return [location + ": expected " + kind]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(location + ": value not in declared enum")
    if kind == "string":
        if len(value) < schema.get("minLength", 0):
            errors.append(location + ": required text missing")
        if "pattern" in schema and re.fullmatch(schema["pattern"], value) is None:
            errors.append(location + ": invalid format")
    if kind == "number":
        for key, compare in [("minimum", lambda a, b: a < b), ("maximum", lambda a, b: a > b),
                             ("exclusiveMinimum", lambda a, b: a <= b)]:
            if key in schema and compare(value, schema[key]):
                errors.append(location + ": outside " + key)
    if kind == "array":
        if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            errors.append(location + ": duplicate array items")
        for i, item in enumerate(value):
            errors += schema_errors(item, schema.get("items", {}), f"{location}[{i}]")
    if kind == "object":
        properties = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(location + ": missing " + key)
        for key, item in value.items():
            if key in properties:
                errors += schema_errors(item, properties[key], location + "." + key)
            elif schema.get("additionalProperties") is False:
                errors.append(location + ": unknown field " + key)
            elif isinstance(schema.get("additionalProperties"), dict):
                errors += schema_errors(item, schema["additionalProperties"], location + "." + key)
    return errors


def read_csv(path, header, schema=None):
    with Path(path).open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != list(header):
            raise ValueError(str(path) + ": headers/order differ from contract")
        rows = list(reader)
    for row in rows:
        if None in row or any(value is None for value in row.values()):
            raise ValueError(str(path) + ": wrong number of fields")
        if schema:
            for key, field in schema["properties"].items():
                if field.get("type") == "number":
                    try:
                        row[key] = float(row[key])
                    except ValueError as exc:
                        raise ValueError(str(path) + ": numeric field missing/invalid: " + key) from exc
    return rows


def utc(text):
    result = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if result.utcoffset() != timezone.utc.utcoffset(result):
        raise ValueError("timestamp must include UTC offset Z or +00:00")
    return result


def validate(source, *, templates=False, stage=None, synthetic=False):
    source = Path(source).resolve()
    base = source.parent if source.is_file() else source
    errors, warnings, diagnostics = [], [], []
    report = {"source": str(source), "evidence_origin": "SYNTHETIC_TEST_ONLY" if synthetic else "IMPORTED_REAL",
              "scientific_validation_status": "NOT_VALIDATED", "ready_for_parameter_fit": False,
              "ready_for_independent_validation_claim": False, "errors": errors, "warnings": warnings,
              "diagnostics": diagnostics}
    if templates:
        report["evidence_origin"] = "UNMEASURED_TEMPLATE"

    def error(message):
        errors.append(message)

    def checked_file(path_text, sha, label):
        path = Path(path_text)
        path = path if path.is_absolute() else base / path
        if not re.fullmatch(r"[0-9a-f]{64}", sha or ""):
            error(label + ": SHA-256 missing/invalid")
        elif not path.is_file():
            error(label + ": supporting raw/certificate file does not exist")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            error(label + ": supporting file hash mismatch")

    def date_checked(value, label):
        try:
            return utc(value)
        except (TypeError, ValueError, AttributeError):
            error(label + ": explicit valid UTC timestamp required")
            return None

    try:
        if source.is_file():
            package = strict_json(source)
            package_schema = strict_json(Path(__file__).parent / "measurement_package.schema.json")
            errors += schema_errors(package, package_schema, "package")
            if errors:
                raise ValueError("JSON package schema rejected")
            if package["provenance"] != report["evidence_origin"]:
                error("JSON provenance differs from invocation; mark synthetic fixtures explicitly")
            form, tables = package["formulation"], package["tables"]
        else:
            form = strict_json(base / "formulation_record.json")
            tables = {name: read_csv(base / (name + ".csv"), schema["properties"], schema)
                      for name, schema in TABLES.items()}
        errors += schema_errors(form, obj(FORM_PROPERTIES), "formulation")
        for name, rows in tables.items():
            for i, row in enumerate(rows):
                errors += schema_errors(row, TABLES[name], f"{name}[{i + 2}]")
        evidence = read_csv(base / "formulation_evidence.csv", EVIDENCE_HEADER)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        error(str(exc))
        report["status"] = "REJECTED"
        return report
    if errors:
        report["status"] = "REJECTED"
        return report
    evidence_ids = [r["evidence_id"] for r in evidence]
    if len(evidence_ids) != len(set(evidence_ids)):
        error("Duplicate formulation evidence ID")
    required_evidence = {row[0] for row in EVIDENCE}
    if not required_evidence.issubset(evidence_ids):
        error("F01-F09 formulation evidence requirements missing")
    if any(r["status"] not in {"OPEN", "ACQUIRED_PENDING_REVIEW", "ACCEPTED", "REJECTED"} for r in evidence):
        error("Unknown formulation evidence status")
    if templates:
        if form["status"] != "OPEN" or any(tables.values()) or any(r["status"] != "OPEN" for r in evidence):
            error("Template check accepts only OPEN formulation/evidence and empty measurement tables")
        if form["evidence_ids"] or any(value is not None for key, value in form.items()
                                      if key not in {"formulation_id", "status", "evidence_ids"}):
            error("OPEN distributed template must not contain selected formulation values")
        report["status"] = "REJECTED" if errors else "EMPTY_CONTRACTS_OK_NOT_DATA"
        return report
    if form["status"] != "FINALIZED":
        error("Unfinalized formulation: fitting/import readiness requires FINALIZED formulation")
    missing = [key for key, value in form.items() if value is None]
    if missing:
        error("Final formulation fields missing: " + ", ".join(missing))
    if not missing:
        if abs(form["endo_mole_fraction_within_dcpd"] + form["exo_mole_fraction_within_dcpd"] - 1) > 1e-6:
            error("DCPD endo/exo fractions must sum to one within DCPD")
        if abs(sum(form["core_component_mass_fractions"].values()) - 1) > 1e-6:
            error("Core component mass fractions must sum to one")
        if form["core_component_mass_fractions"].get("dcpd", 0) <= 0:
            error("DCPD branch requires positive measured core DCPD fraction")
        if min(form["active_concentration_mol_m3"], form["catalyst_loading_mass_fraction"], form["active_fraction"]) <= 0:
            error("Reactive formulation requires measured positive catalyst loading/activity")
        date_checked(form["finalized_at_utc"], "formulation.finalized_at_utc")
    if not required_evidence.issubset(form["evidence_ids"]):
        error("Final formulation must reference accepted F01-F09 evidence")
    for row in evidence:
        if row["evidence_id"] in required_evidence:
            if row["status"] != "ACCEPTED" or not row["reviewer"]:
                error(row["evidence_id"] + ": accepted human-reviewed formulation evidence missing")
            checked_file(row["raw_data_path"], row["raw_sha256"], row["evidence_id"])
            date_checked(row["review_date_utc"], row["evidence_id"])

    def index(name, key):
        found = {}
        for row in tables[name]:
            if row[key] in found:
                error(name + ": duplicate " + key + " " + row[key])
            found[row[key]] = row
        return found

    specimens = index("specimens", "specimen_id")
    runs = index("runs", "run_id")
    calibrations = index("calibrations", "calibration_id")
    records = index("protocol_records", "record_id")
    observations = index("observations", "observation_id")
    for name in ("specimens", "runs", "calibrations", "protocol_records", "observations"):
        if not tables[name]:
            error(name + ": empty required data table")

    def record_ref(value, label):
        if value not in records:
            error(label + ": missing protocol record " + value)

    for row in records.values():
        checked_file(row["raw_data_path"], row["raw_sha256"], "record " + row["record_id"])
    for row in tables["catalyst_location_trace"]:
        if row["formulation_id"] != form["formulation_id"]:
            error("Catalyst-location trace formulation differs from finalized record")
        for key, value in row.items():
            if key.endswith("_record_id"):
                record_ref(value, "catalyst_location_trace." + key)
        checked_file(row["raw_data_path"], row["raw_sha256"], "trace " + row["trace_id"])
    for key in ["matrix_batch_and_cure_record_id", "pmma_shell_record_id", "catalyst_spatial_activity_trace_record_id",
                "storage_and_exposure_record_id", "selection_rationale_record_id"]:
        if form[key] is not None:
            record_ref(form[key], "formulation." + key)
    batch_roles = {}
    for specimen in specimens.values():
        if specimen["formulation_id"] != form["formulation_id"]:
            error("Specimen formulation differs from finalized record")
        record_ref(specimen["assignment_record_id"], specimen["specimen_id"])
        date_checked(specimen["assignment_frozen_utc"], specimen["specimen_id"])
        batch_roles.setdefault(specimen["batch_id"], set()).add(specimen["role"])
    for batch, roles in batch_roles.items():
        if "held_out" in roles and len(roles) > 1:
            error(batch + ": held-out batch leaked into calibration/pilot")
    for run in runs.values():
        if run["specimen_id"] not in specimens:
            error(run["run_id"] + ": unknown specimen")
            continue
        specimen = specimens[run["specimen_id"]]
        start = date_checked(run["test_start_utc"], run["run_id"])
        frozen = date_checked(specimen["assignment_frozen_utc"], specimen["specimen_id"])
        if start and frozen and frozen >= start:
            error(run["run_id"] + ": assignment was not frozen before acquisition")
        record_ref(run["protocol_record_id"], run["run_id"])
        record_ref(run["environment_record_id"], run["run_id"])
    for cal in calibrations.values():
        lo = date_checked(cal["valid_from_utc"], cal["calibration_id"])
        hi = date_checked(cal["valid_to_utc"], cal["calibration_id"])
        if lo and hi and lo >= hi:
            error(cal["calibration_id"] + ": invalid calibration validity interval")
        if cal["range_min"] >= cal["range_max"]:
            error(cal["calibration_id"] + ": invalid calibration range")
        if cal["quantity"] not in UNITS or cal["unit"] != UNITS.get(cal["quantity"]):
            error(cal["calibration_id"] + ": wrong calibration quantity/unit")
        record_ref(cal["method_record_id"], cal["calibration_id"])
        checked_file(cal["certificate_path"], cal["certificate_sha256"], cal["calibration_id"])
        parents = list(filter(None, cal["parent_calibration_ids"].split("|")))
        if cal["kind"] == "derived_reduction" and not parents:
            error(cal["calibration_id"] + ": derived result lacks instrument calibration chain")
        if any(p not in calibrations for p in parents):
            error(cal["calibration_id"] + ": parent calibration missing")

    def visit(cid, stack):
        if cid in stack:
            error("Calibration dependency cycle: " + " -> ".join(stack + [cid]))
            return
        for parent in filter(None, calibrations[cid]["parent_calibration_ids"].split("|")):
            if parent in calibrations:
                visit(parent, stack + [cid])
    for cid in calibrations:
        visit(cid, [])
    by_run = {rid: [] for rid in runs}
    time_keys = set()
    for obs in observations.values():
        label = obs["observation_id"]
        if obs["unit"] != UNITS[obs["observable"]]:
            error(label + ": wrong unit; expected " + UNITS[obs["observable"]])
        if obs["observable"] in FRACTIONS and not 0 <= obs["value"] <= 1:
            error(label + ": fraction outside [0,1]")
        if obs["observable"] not in SIGNED and obs["value"] < 0:
            error(label + ": nonnegative physical quantity required")
        if obs["observable"] in {"temperature", "outer_radius", "density", "elastic_modulus"} and obs["value"] <= 0:
            error(label + ": positive physical quantity required")
        checked_file(obs["raw_data_path"], obs["raw_sha256"], label)
        key = (obs["run_id"], obs["sample_id"], obs["observable"], obs["time_s"])
        if key in time_keys:
            error(label + ": duplicate observable/run/sample/time")
        time_keys.add(key)
        if obs["run_id"] not in runs:
            error(label + ": unknown run")
            continue
        by_run[obs["run_id"]].append(obs)
        cal = calibrations.get(obs["calibration_id"])
        if not cal:
            error(label + ": missing calibration")
            continue
        if cal["quantity"] != obs["observable"] or cal["unit"] != obs["unit"]:
            error(label + ": calibration quantity/unit mismatch")
        if not cal["range_min"] <= obs["value"] <= cal["range_max"]:
            error(label + ": outside calibration range")
        start = date_checked(runs[obs["run_id"]]["test_start_utc"], label)
        lo, hi = date_checked(cal["valid_from_utc"], label), date_checked(cal["valid_to_utc"], label)
        if start and lo and hi:
            try:
                acquisition = start + timedelta(seconds=obs["time_s"])
                if not lo <= acquisition <= hi:
                    error(label + ": expired/not-yet-valid calibration")
            except OverflowError:
                error(label + ": time_s exceeds representable acquisition time")
    for table in ("capsule_tests", "release_tests", "cure_tests", "fracture_tests"):
        seen = set()
        for row in tables[table]:
            if row["run_id"] in seen:
                error(table + ": duplicate run metadata")
            seen.add(row["run_id"])
            if row["run_id"] not in runs:
                error(table + ": unknown run")
            for key, value in row.items():
                if key.endswith("_record_id"):
                    record_ref(value, table + "." + key)
            if table == "capsule_tests":
                refs = {"lower_bound_observation_id": row["censoring"] in {"none", "right", "interval"},
                        "upper_bound_observation_id": row["censoring"] in {"left", "interval"}}
                if row["censoring"] == "none" and row["outcome"] == "no_event":
                    error("No-event capsule test must be censored")
                for key, required in refs.items():
                    ref = observations.get(row[key])
                    if required and (not ref or ref["run_id"] != row["run_id"] or ref["observable"] != "force"):
                        error(table + ": missing/mismatched force threshold " + key)
                if row["censoring"] == "interval":
                    a, b = observations.get(row["lower_bound_observation_id"]), observations.get(row["upper_bound_observation_id"])
                    if a and b and a["value"] > b["value"]:
                        error("Censoring lower bound exceeds upper bound")
    stage_runs = [rid for rid, run in runs.items() if run["specimen_id"] in specimens and
                  (stage is None or specimens[run["specimen_id"]]["stage"] == stage)]
    if not stage_runs:
        error("No measurements for requested stage")
    for rid in stage_runs:
        stage_name = specimens[runs[rid]["specimen_id"]]["stage"]
        observations_run = by_run[rid]
        quantities = {o["observable"] for o in observations_run}
        missing = REQUIRED[stage_name] - quantities
        if missing:
            error(rid + ": required observations missing: " + ", ".join(sorted(missing)))
        metadata = {"rupture": "capsule_tests", "release": "release_tests", "cure": "cure_tests", "fracture": "fracture_tests"}.get(stage_name)
        rows = [r for r in tables.get(metadata, []) if r["run_id"] == rid]
        if metadata and len(rows) != 1:
            error(rid + ": exactly one stage metadata row required")
        if stage_name in {"geometry", "rupture"}:
            zero = {o["observable"]: o for o in observations_run if o["time_s"] == 0}
            if {"outer_radius", "inner_radius", "shell_thickness"}.issubset(zero):
                a, b, h = (zero[k] for k in ("outer_radius", "inner_radius", "shell_thickness"))
                if not 0 < b["value"] < a["value"]:
                    error(rid + ": paired capsule radii inconsistent")
                if not 0 < h["value"] < a["value"]:
                    error(rid + ": shell thickness physically inconsistent")
                diagnostics.append({"run_id": rid, "geometry_closure_residual_m": a["value"] - b["value"] - h["value"],
                                    "interpretation": "Review segmentation covariance and uncertainty; no automatic tolerance"})
            else:
                error(rid + ": paired geometry must be recorded at time_s=0")
        if stage_name == "release":
            ledger_names = {"reservoir_mass", "neck_mass", "crack_mass", "external_loss_mass",
                            "cumulative_in_mass", "cumulative_out_mass"}
            initial = [o for o in observations_run if o["observable"] == "initial_mass" and o["time_s"] == 0]
            if len(initial) != 1:
                error(rid + ": exactly one initial_mass at time_s=0 required")
            grouped = {}
            for observation in observations_run:
                if observation["observable"] in ledger_names:
                    grouped.setdefault((observation["sample_id"], observation["time_s"]), {})[observation["observable"]] = observation
            for (sample, time), ledger in grouped.items():
                if ledger_names - ledger.keys():
                    error(rid + ": incomplete synchronized mass ledger")
                elif len(initial) == 1:
                    values = {key: row["value"] for key, row in ledger.items()}
                    residual = (initial[0]["value"] + values["cumulative_in_mass"]
                                - values["reservoir_mass"] - values["neck_mass"] - values["crack_mass"]
                                - values["external_loss_mass"] - values["cumulative_out_mass"])
                    uncertainty = math.sqrt(initial[0]["standard_uncertainty"] ** 2 +
                                            sum(row["standard_uncertainty"] ** 2 for row in ledger.values()))
                    diagnostics.append({"run_id": rid, "sample_id": sample, "time_s": time,
                                        "mass_closure_residual_kg": residual,
                                        "uncorrelated_standard_uncertainty_kg": uncertainty,
                                        "interpretation": "Diagnostic only; covariance, loss accounting and preregistered tolerance require review"})
        if stage_name == "cure" and rows:
            expected = {"DSC_dynamic": {"heat_flow", "heat_conversion"}, "DSC_isothermal": {"heat_flow", "heat_conversion"},
                        "spectroscopy": {"romp_conversion", "network_conversion"},
                        "rheometry": {"storage_modulus", "loss_modulus", "viscosity", "frequency"},
                        "activity_assay": {"active_catalyst_concentration"}}[rows[0]["method"]]
            if expected - quantities:
                error(rid + ": method-specific cure observations missing: " + ", ".join(sorted(expected - quantities)))
        if stage_name == "fracture" and rows:
            mode = rows[0]["declared_mode"]
            energy = {"I": "GIc", "II": "GIIc", "III": "GIIIc"}.get(mode, "Gc_mixed")
            if energy not in quantities:
                error(rid + ": separate critical energy required: " + energy)
            wrong = ({"GIc", "GIIc", "GIIIc", "Gc_mixed"} & quantities) - {energy}
            if wrong:
                error(rid + ": critical energy label differs from declared mode; parasitic energies use GI/GII/GIII")
            warnings.append(rid + ": pure-mode naming requires reviewed front-wise partition and friction/damage controls")
    roles = {specimens[runs[rid]["specimen_id"]]["role"] for rid in stage_runs}
    if "held_out" not in roles:
        warnings.append("No held-out measurements; independent prediction assessment unavailable")
    if any(r["review_status"] != "REVIEWED" for r in records.values()):
        warnings.append("Protocol/reduction records await human scientific review")
    warnings.append("Hashes/metadata do not establish scientific truth; review chemistry, calibration, censoring, covariance, exclusions and preregistered tolerances")
    report.update(status="REJECTED" if errors else "STRUCTURALLY_ACCEPTABLE_AWAITING_SCIENTIFIC_REVIEW",
                  observation_count=len(observations), specimen_count=len(specimens), stage=stage)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check-templates", action="store_true")
    parser.add_argument("--stage", choices=sorted(REQUIRED))
    parser.add_argument("--synthetic-tests", action="store_true", help="Explicitly label test fixtures; never for experimental observations")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = validate(args.source, templates=args.check_templates, stage=args.stage, synthetic=args.synthetic_tests)
    rendered = json.dumps(result, indent=2)
    if args.report:
        args.report.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    raise SystemExit(1 if result["errors"] else 0)
