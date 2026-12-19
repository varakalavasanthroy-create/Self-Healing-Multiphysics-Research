"""Read native Fluent HDF5 monitor definitions and verify historical continuity scaling."""
import json
from pathlib import Path
import re

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
V02 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02")
V06 = HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v06")

CHECKPOINT = V02/"FLUENT_PRESSURE_AMG_PROBE/accepted_step_10"
EXPLICIT = V06/"A03_VOF_EACH_ITERATION_01/step_11_failed"
IMPLICIT = V06/"A03_VOF_IMPLICIT_COMPRESSIVE_02/step_11_failed"
KEYS = ("scale?", "local?", "compute-local?", "normalize?", "transient/normalize-by-max?",
        "transient/normalize-by-first-every-dt?", "consistent-scaling?", "continuity-scaling-method",
        "enhanced-continuity-residual?", "n-maximize-norms", "convergence-criterion-type")


def read(stem):
    with h5py.File(str(stem)+".cas.h5", "r") as native_case:
        scheme = native_case["settings/Rampant Variables"][0].decode(errors="replace")
        options = {}
        for key in KEYS:
            match = re.search(r"^\(residuals/"+re.escape(key)+r" ([^\r\n]*)\)$",scheme,re.M)
            assert match,key
            options[key] = match[1]
    with h5py.File(str(stem)+".dat.h5", "r") as native_data:
        folder = native_data["results/residuals/phase-1/continuity"]
        sequence = folder["data"][:]
        iterations = folder["iterations"][:]
        assert len(sequence)==len(iterations) and sequence.shape[1]>=2
        assert len(sequence)>5 and np.isfinite(sequence).all() and sequence[-1,1]>0
    return options,sequence,iterations


def main():
    records = {}
    series = {}
    for name, stem, expected in (("accepted_15ns",CHECKPOINT,None),
                                 ("explicit_every_iteration_16p5ns",EXPLICIT,1.7619),
                                 ("implicit_compressive_16p5ns",IMPLICIT,.53635)):
        options,quantity,index = read(stem)
        series[name] = (quantity,index)
        raw,scale = map(float,quantity[-1,:2])
        displayed = raw/scale
        if expected:
            assert abs(displayed/expected-1) < 3e-5
        records[name] = {"path_from_project":stem.relative_to(HERE.parents[1]).as_posix(),
                         "settings_from_CFF":options,"recorded_last_iteration":int(index[-1]),
                         "native_history_column_1_last":raw,"native_history_column_2_last":scale,
                         "columns_ratio_matches_continuity_report":displayed,
                         "reported_terminal_residual":expected,
                         "first_five_history_column_1_max":float(quantity[:5,0].max())}
    items = list(records.values())
    assert all(k["settings_from_CFF"]==items[0]["settings_from_CFF"] for k in items)
    q,idx = series["accepted_15ns"]
    for name, (seq,ind) in series.items():
        assert np.array_equal(seq[:len(q)],q) and np.array_equal(ind[:len(idx)],idx), name
    with (HERE/"A03_RESIDUAL_SCALING_READBACK.json").open("x",encoding="utf8") as out:
        json.dump({"common_saved_history_through":int(idx[-1]),"records":records,
                   "same_scale_options_and_predecessor":True,
                   "terminal_continuity_scale_common":len(set(k["native_history_column_2_last"] for k in items))==1,
                   "interpretation":"Common native reporting convention and retained scale. Comparison establishes numeric gate outcomes only. A scaled continuity residual is not a physical phase flux or a local conservation norm."},out,indent=2)


if __name__=="__main__":
    main()
