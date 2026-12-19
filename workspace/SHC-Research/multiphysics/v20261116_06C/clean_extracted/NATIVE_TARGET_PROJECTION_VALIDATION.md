# Native target / independent projection

Execution v20261116_06C;2026-11-16 Asia/Calcutta. Python3.12; native sources MAPDL2026R1. No new native solve. Source hashes and exact paths: SOURCE_NATIVE_MANIFEST.json. All materials remain benchmark assumptions.

Actual CONTA174/TARGE170 IDs and connectivity were read from RST, not assumed identical across surfaces. Underlying solids are matched by complete face-node membership; explicit initial coincidence and face orientation checked. NMISC46..49 contain active target IDs, matched to the target connectivity. IDs fit exactly in the stored floating precision; no unsupported large-ID identity claim. A native*GET ID export was not executed.

The reference four Gauss locations are defined by the linear face interpolation. Each deformed contact point is projected by Newton inversion onto the actual deformed target bilinear surface, matching physicalX/Z with the fixed+Y normal appropriate to NLGEOM,OFF. Projection outside target bounds fails. Native closest-integration-point samples associated with I/J/K/L are compared in their documented order, without sorting or fitted permutations. Max penetration residual=9.88523281068135e-18m; max tangential projection residual=3.9091465258659384e-19m.

This is an independently justified geometric comparison, not an export of hidden native projected-point coordinates. Deformed geometrical normals and small-strain reference normals must not be confused; the computation deliberately retains the native small-deformation normal. Exact proprietary internal correspondence remains CONDITIONAL.

Release261 primary reference: https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_CONTA174.html . ETABLE CONT values are element averages. Stored nodal contact values correspond to nearest integration points. Contact-force/area nodal quantities have surrounding-element caveats; they are not used as independent quadrature weights.
