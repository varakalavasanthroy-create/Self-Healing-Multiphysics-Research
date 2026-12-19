"""Quantify how native ETABLE TVOL resolution limits the frozen test."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RETRY = HERE / "retry_inward"
SOURCE = RETRY / "Sealed_Blind_Slit_files/dp0/SYS-1/MECH/sealed_slit_native.csv"
PLAN = RETRY / "FROZEN_NATIVE_ACCEPTANCE.json"
RESULT = RETRY / "NATIVE_CAVITY_VERIFICATION.json"


def main():
    data = list(csv.DictReader(SOURCE.read_text().splitlines()))
    fixture = json.loads(PLAN.read_text())["fixture"]
    v0 = fixture["reference_volume_m3"]
    dVdu = fixture["tip_dV_dStroke_m2"]
    displacement = np.array([float(row["stroke_m"]) for row in data])
    volumes = np.array([float(row["volume_m3"]) for row in data])
    m = np.array([float(row["mass_kg"]) for row in data])
    exact = v0 + dVdu*displacement
    rounded_native = volumes.astype(np.float32)
    rounded_exact = exact.astype(np.float32)
    ulp = np.spacing(np.float32(v0))
    floor = float(ulp/2/np.max(abs(dVdu*displacement)))
    observed = float(np.max(abs(volumes-exact))/np.max(abs(dVdu*displacement)))
    assert np.array_equal(rounded_native,rounded_exact)
    assert observed <= floor and np.all(m==0.)
    assert np.max(abs(volumes-rounded_native.astype(float))) < 1e-25
    limits = json.loads(PLAN.read_text())["limits"]
    requirement = limits["delta_volume_relative_error_vs_exact_max_abs_delta"]
    assert floor > requirement
    records = {"status": "RAW_TVOL_PRECISION_INSUFFICIENT_FOR_FROZEN_VOLUME_CRITERION",
               "native_states": len(data), "native_states_matching_float32_quantized_exact_volume": int(np.sum(rounded_native==rounded_exact)),
               "typical_ULP_m3": float(ulp), "peak_exact_volume_delta_m3": float(np.max(abs(dVdu*displacement))),
               "half_ULP_as_fraction_of_peak_delta": floor, "observed_normalized_volume_error": observed,
               "frozen_normalized_volume_error_limit": requirement,
               "native_mass_records_all_zero": True,
               "mass_scope": "The retry lacks MP,DENS for material 242. Zero TMAS makes relative mass drift unobservable.",
               "sha256": {path.relative_to(HERE).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (SOURCE, PLAN, RESULT)},
               "scope": "Observed output resolution of POST1 NMISC,3 TVOL. This diagnostic does not identify the precision of the equation system. "
                        "A precision-preserving readback is needed to apply the unchanged frozen criterion."}
    with (HERE / "NATIVE_VOLUME_MASS_DIAGNOSTIC.json").open("x", encoding="utf8") as stream:
        json.dump(records,stream,indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
