# Full solid quality check

Execution v20261116_06C;2026-11-16 Asia/Calcutta. Python3.12; native sources MAPDL2026R1. No new native solve. Source hashes and exact paths: SOURCE_NATIVE_MANIFEST.json. All materials remain benchmark assumptions.

Original and final coordinates come from native RST; full supported HEX8/prism interpolation used at2x2x2 Gauss points. DEFORMED_MESH_QUALITY.csv includes every supported solid from the six source variants: 49920 rows, volumes,minimum determinants,scaled Jacobians,conditioning and crack-front radii. All determinants remain positive. Minimum deformed scaled Jacobian=0.9970489217210152. Aspect warnings are retained in native ERR; good scaled Jacobians do not negate anisotropic aspect ratios.

Because spatial pressure is not converged, the mesh is NOT generally qualified for the accepted output of interest. Positive Jacobians pass an inversion screen only. No elements,crack-front nodes or ligament connectivity were removed to manufacture a pass.
