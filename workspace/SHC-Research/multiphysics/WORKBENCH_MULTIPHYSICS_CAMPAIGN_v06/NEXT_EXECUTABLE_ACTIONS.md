# Next eligible research actions

## Independent Fluent

Keep A03 at the hash-verified 15 ns predecessor. The smallest discriminating benchmark is a static meniscus at the actual vent with matched phase properties, wall angle, local mesh and pressure boundary. Use native curvature, pressure jump, velocity and boundary flux diagnostics to distinguish contact-line force balance from the transient VOF update. The existing isolated circle can contextualize the discretization error, while it lacks the vent and wall contact line. Another A03 continuation requires both a new diagnosed numerical change and a reproducible way to observe conservation through the phase update. Use a supported Fluent step-integrated VOF flux diagnostic if available. Preserve the unchanged continuity threshold and prohibit continuation from either V06 endpoint. [ANSYS 2026 R1 VOF options](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_sec_multiphase_setup.html)

## Mode I fracture

Recover batch-matched resin grade, hardener and ratio, cure history and temperature and rate metadata, followed by valid precracked Mode I resistance for the actual material. Add calibrated strength and a traction–separation law if selecting cohesive evolution. Use the admitted 10 nm stationary calculation within its demonstrated window scope. Obtain independent numerical compatibility and pointwise resolution before applying a local initiation criterion. The epoxy comparator only supports conditional resistance and extrapolation screens.

## Read-only package verification

From the V06 directory, run the Python verifier against the portable archive. It reads the package manifest and verifies each member path, length and SHA-256. No engineering program or solver opens.

```powershell
rtk proxy ..\..\.venv\Scripts\python.exe -B .\package_v06.py --verify .\REPRODUCIBLE_EVIDENCE_PACKAGE.zip
```
