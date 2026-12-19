# Native CINT diagnosis

Execution stage5_20261116_05;2026-11-16. Python3.12.14; NumPy2.5.4; native MAPDL2026R1 Build26.1 Academic Research. Inputs: criteria.json, per-export manifest.json, native decks and source SHA256. All reported fracture results are numerical, not experimental.

Finding: empty activated-element listings do NOT demonstrate invalid native J. Corrected official VM2562D and the homogeneous3D solves return nonzero fracture values that agree with appropriate references and independently integrated FE fields, while their member-list output remains headers only. Exact internal domain identity remains UNPROVED.

New reproducible state finding: the release-matched official2D input subset, regenerated with documented _GEOMGEN=1, entered POST1 without SET. It produced four no-crack-tip-data warnings and zero K/J/MF/TS. That attempt is REJECTED as fracture evidence despite process exit0. A fresh identical solve with only SET,LAST inserted after POST1 returns the expected nonzero values below and retains just the original solid-model/FE-boundary warning. This is a diagnosed POST1 result-loading issue for that attempt, not proof that it caused Stage4 empty element lists: Stage4 already used SET,LAST.


 PARAMETER STATUS- K  (      9 PARAMETERS DEFINED)
                  (INCLUDING        3 INTERNAL PARAMETERS)

 NAME                              VALUE                        TYPE  DIMENSIONS
 K                                 1.00217062                  SCALAR

 PARAMETER STATUS- J  (      9 PARAMETERS DEFINED)
                  (INCLUDING        3 INTERNAL PARAMETERS)

 NAME                              VALUE                        TYPE  DIMENSIONS
 J                                3.024571557E-008             SCALAR

 PARAMETER STATUS- MF  (      9 PARAMETERS DEFINED)
                  (INCLUDING        3 INTERNAL PARAMETERS)

 NAME                              VALUE                        TYPE  DIMENSIONS
 MF                               3.023681712E-008             SCALAR

 PARAMETER STATUS- TS  (      9 PARAMETERS DEFINED)
                  (INCLUDING        3 INTERNAL PARAMETERS)

 NAME                              VALUE                        TYPE  DIMENSIONS
 TS                              -0.566813386                  SCALAR

The2D diagnostic uses the official psi/inch convention; it is deliberately separate from SI production data. Relative to the official targets K=1 and J=0.303e-7, corrected values agree. The full official3D branches contain SHPP,OFF; they were not executed. No shape guard was disabled. Only the2D branch was run, not claimed a complete official3D verification.

Hypothesis audit:

* Syntax: documented CTNC/NORM/EDIR/NCON/UMM/LIST syntax was checked against release261; no unsupported invented commands were used. CTNC on a planar front is appropriate; the internally listed extension component matching FRONT is not alone invalid.
* POST1 state: diagnosed for official first attempt. PREP7/SOLUTION LIST metadata and POST1 fracture results are distinct.
* Stored domain structures/output visibility: likely limitation or lifetime/state issue; not a confirmed ANSYS defect. All-node/contour, explicit UMM and before/after solve lists were tried. The documented RST CINT format stores tip/contour results but does not document matching activated element sets. Absence of an export is not absence of an integration calculation.
* Front connectivity/material failure: actual RST fronts/connectivity, homogeneous materials, sign/frame tests and independent J give no evidence of such failure in these benchmarks. This inference does not repair heterogeneous capsule contours or loaded contact.
* Genuine invalid domain construction: not supported by these numerical comparisons. Native domain membership remains BLOCKED and is never asserted equal to independent q supports. Homogeneous method admission instead uses the documented independent alternative route with reference, refinement, energy and native comparisons.

Installed help search found no standalone CINT/Fracture Guide pages in the local help tree. Release-matched primary online references were used; installed full-guide access is not claimed. See INSTALLED_HELP_CHECK.json.

Sources: [CINT261](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_cmd/Hlp_C_CINT.html), [official VM256](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_vm/Hlp_V_VM256.html), [official input](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_vm/Hlp_V_VM256TXT.html), [RST CINT format](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_prog/Hlp_P_INT1_2.html). Downloaded original source, its hash and instrumented decks are preserved. No experimental validation follows from these checks.
