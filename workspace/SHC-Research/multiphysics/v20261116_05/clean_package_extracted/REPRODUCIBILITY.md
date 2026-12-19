# Reproduce the numerical evidence

Python3.12 with existing NumPy, SciPy, PyMAPDL Reader and Matplotlib. No new dependency was installed. NumPy alone suffices for `recompute.py` and the FE tests. The standalone archive includes native-field NPZ exports, q-support contributions, source code/tests, result tables and required manifests. Raw original RST sources outside this increment and oversized scratch/quadrature arrays are indexed by actual path,size,SHA256; native source binaries are not invented on another host.

From SHC-Research run `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_05\recompute.py`. Optional `--input` selects an exported fields.npz with its adjacent source manifest; `--output` must not already exist. From a clean extracted package run the same Python executable with `<extracted>/recompute.py --output <new-directory>`. The postprocessor uses package-relative imports and fields; no original absolute path is required for this replay. `SHC_WORKSPACE_ROOT` optionally locates live original evidence for native workflows. Native execution requires the licensed configured local executable and guarded resources, not just the ZIP.

Run the18 methods with `rtk proxy .venv\Scripts\python.exe -m unittest discover -s multiphysics\v20261116_05 -p test_domain_j.py -v`. No actual POSIX-host execution was performed. Do not rerun the campaign-wide postprocess/report builders over populated evidence; use a fresh version or the immutable replay entry point.

Only the homogeneous J extraction scope passes. The four historical conditional capsule IDs, zero qualified capsule fractures, zero ruptures, zero production Fluent and zero experimental validations remain unchanged. Two old optimizer tests stay EXCLUDED.
