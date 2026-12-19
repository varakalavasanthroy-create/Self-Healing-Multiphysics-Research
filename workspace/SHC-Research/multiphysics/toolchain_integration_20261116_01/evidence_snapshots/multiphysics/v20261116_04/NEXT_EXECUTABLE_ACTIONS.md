# Next scientifically permitted steps

Stage4 v20261116_04;2026-11-16. The homogeneous reference and mesh-change screens pass, but full fracture admission is BLOCKED. Do not rerun native scripts in populated attempt directories.

1. Read-only package verification from SHC-Research:
   `rtk proxy .venv\Scripts\python.exe multiphysics\v20261116_04\verify_package.py`
2. Smallest physics-gate implementation: in a fresh version, implement an independent domain-integral J calculation on ONE exported I_L0_A02 native mesh using its element connectivity, displacement gradients, constitutive tensor and documented radial weighting. Persist integration elements and weights, check units/sign/orientation, and validate against the analytical reference AND native per-contour J before any domain-admission decision. The existing radial-set CSV is not that calculation. Alternatively obtain a supported native activated-set export from ANSYS; empty CINT LIST is not evidence.
3. Resolve element-shape/aspect qualification for the intended near-tip quantities; reference agreement alone does not approve arbitrary crack meshes.
4. Only after the complete homogeneous fracture gate passes, qualify frictionless II/III/mixed contact at a common1.5GPa core, retaining old2GPa variants separately. Respect the documented restriction on contact elements inside CINT domains unless their pressure is negligible and justified.
5. Obtain target shell/matrix/interface fracture or approved conditional damage data, demonstrate native breach, map physical aperture and prove core-to-crack connectivity before production Fluent admission.

No shear/contact, rupture, cure, recovery or production Fluent expansion is currently permitted by the scientific gates. No target experimental validation exists. All240 registry statuses are preserved.
