# Native Workbench sealed blind-slit result

**The sign-corrected fixture solved all 40 states. The frozen verification decision is FAILED.** Native pressure, reaction, gauge work and zero-flow checks passed. The stored mass could not be measured and the native volume output could not resolve the frozen increment tolerance. No G01 damage, hydraulic or production gate changed.

## Native attempts

Both attempts ran inside Workbench Mechanical 2026 R1. The existing exclusive solver guard allowed two cores and found no competing solver. The first attempt stopped after HSFLD242 reported a nonpositive total volume. It used outward geometric face winding, which gives native HSFLD242 pyramids the wrong sign for this fixture. The historical V11 native RST confirms inward face winding for all 3,702 successful `ESURF` elements. The single retry inverted only the 18 HSFLD242 element face windings and preserved physical geometry, material, load and all verification limits. See `V11_NATIVE_HSFLD_ORIENTATION.json`, both native `solve.out` transcripts and the parent/attempt acceptance records. The retry completed in 16.547 seconds with no solver errors and retained the inactive shape-checking and sparse-pivot warnings. [ANSYS 2026 R1 Structural Analysis Guide, Hydrostatic Fluid Elements](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_str/strhydrodefine.html)

| Quantity | Native result | Frozen decision |
| --- | ---: | --- |
| Absolute cavity pressure at +30 nm stroke | 97,526.2447 Pa | Pass |
| Absolute cavity pressure at −20 nm stroke | 103,956.6744 Pa | Pass |
| Maximum pressure error against independent EOS | 0.382315 Pa | Pass, ≤10 Pa |
| Maximum normalized reaction error | 0.010063% | Pass, ≤1% |
| Maximum normalized work error | 0.018256% | Pass, ≤1.5% |
| Normalized net reaction work after the closed cycle | 0.004040% | Pass, ≤1% |
| Largest raw increment error divided by peak exact increment | 0.591853% | Fail, ≤0.01% |
| Native stored-mass drift | Unobservable | Fail, positive measurable native mass required |

All 40 native `TVOL` records match float32-rounded exact geometric volumes. At the cavity baseline, one float32 ULP equals `2.16840e−19 m³`. A half ULP equals 0.602335% of the `1.8e−17 m³` peak exact stroke volume. The observed `TVOL` error is consistent with this reporting limit. The comparison does not resolve the internal solver volume precision. Native `TMAS` was zero at all states. The fixture input omitted the density that the historical V11 input specified with `MP,DENS,3,969.90312`. No reported boundary flux is compatible with the closed condition, while zero stored-mass readback cannot establish relative mass conservation.

The next bounded diagnostic should validate a precision-preserving volume-increment readback for the existing fluid geometry and document the native density and mass output convention. Independent deformed-coordinate reconstruction could certify the geometric increment and provide a reference for a higher-precision native output. Validate that comparison before applying the same unchanged thresholds. The fixed topology also leaves wet-face activation, pressure transfer when the slit first becomes accessible, capillary entry, physical crack growth and venting unqualified. [ANSYS 2026 R1 HSFLD242 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html)

The saved files are `retry_inward/Sealed_Blind_Slit.wbpj`, `retry_inward/Sealed_Blind_Slit.wbpz`, `retry_inward/NATIVE_CAVITY_PRESSURE_WORK_COMPARISON.csv`, `NATIVE_VOLUME_MASS_DIAGNOSTIC.json` and the SHA-256-indexed `NATIVE_SEALED_SLIT_DECISION.json`. The first and second native attempts remain in their separate Workbench project directories.
