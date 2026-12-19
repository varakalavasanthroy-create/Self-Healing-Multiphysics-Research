"""Convert saved native cell inventories to the MATLAB exchange format."""
from pathlib import Path

import numpy as np
from scipy.io import savemat

HERE = Path(__file__).resolve().parent
names = ["A03_VOF_EACH_ITERATION_01", "A03_VOF_IMPLICIT_COMPRESSIVE_02"]
payload = {}
for i, name in enumerate(names,1):
    folder = HERE/name
    with np.load(folder/"BASELINE_FIELDS.npz") as start, np.load(folder/"step_11_failed.npz") as end:
        assert np.array_equal(start["xy_m"],end["xy_m"])
        assert np.array_equal(start["volume_per_depth_m2"],end["volume_per_depth_m2"])
        payload[f"Trial{i}"] = {"folder": name, "area_m2": start["volume_per_depth_m2"],
                                "densities_kg_m3": start["constant_phase_densities"],
                                "alpha0": start["alpha"], "alpha1": end["alpha"],
                                "time0": start["time_s"], "time1": end["time_s"]}
with (HERE/"FLUENT_NATIVE_PHASE_INVENTORIES.mat").open("xb") as f:
    savemat(f,payload,do_compression=True)
