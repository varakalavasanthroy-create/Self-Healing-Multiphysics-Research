# Executed Stage6C evidence

Execution v20261116_06C;2026-11-16 Asia/Calcutta. Python3.12; native sources MAPDL2026R1. No new native solve. Source hashes and exact paths: SOURCE_NATIVE_MANIFEST.json. All materials remain benchmark assumptions.

Commands from SHC-Research: `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_06C\analyze.py`; `rtk proxy .venv\Scripts\python.exe -m unittest discover -s multiphysics\v20261116_06C -p test_adverse.py -v`; `... finalize.py`. Read-only validation checked every Stage6B delivered and full-native manifest hash before processing. Existing six solves are evidence, not new runs. Native materials E3.4GPa,nu.35 and physical dimensions/load were unchanged. No solver process was closed or relaunched; no license/network/global setting changed.

Full patch comparison criteria and81/161 samples with bilinear/mean methods were frozen before spatial results in criteria.json. Full and interior regions were both retained; an interior pass cannot hide full-patch failure.

{
  "region": "FULL",
  "n": 161,
  "interpolation": "bilinear",
  "comparison": "middle_fine",
  "relative_L1": 0.12734153200370368,
  "relative_L2": 0.17485684245014185,
  "relative_Linf": 0.5519863184106285
}

Spatial pressure Gate6A is REJECTED. Existing scalar maximum-pressure change0.009267% did not establish spatial convergence. All20 adverse categories plus3 actual-data methods are exercised; software regression success is not native model qualification. Jacobian,projection,incremental energy and unit checks provide separate numerical evidence, not physical validation.
