# Unit invariance

Execution v20261116_06C;2026-11-16 Asia/Calcutta. Python3.12; native sources MAPDL2026R1. No new native solve. Source hashes and exact paths: SOURCE_NATIVE_MANIFEST.json. All materials remain benchmark assumptions.

{
  "displacement_relative_L2": 1.9326102719431467e-16,
  "reaction_relative_L2": 3.1472776615070657e-16,
  "units": "N->MN; metre unchanged; modulus,pressure,force,energy numeric values divided1e6; recoverSI multiplying1e6; penetration/FTOLN in m unchanged",
  "conditioning": "Numeric warning threshold changed; no dimensionless matrix condition number computed or improvement asserted"
}

Length,displacement,FTOLN and penetration remain metres. Force unit is MN; stress/modulus are MN/m2 and energy MN*m. Stiffness Force/Length3 scales by1e-6 numerically; physical value is unchanged. Prior native pressure/penetration invariance and current full displacement/reaction vectors agree. Warning disappearance does not certify a better dimensionless spectrum. No stiffness-matrix eigenvalue condition number was calculated.
