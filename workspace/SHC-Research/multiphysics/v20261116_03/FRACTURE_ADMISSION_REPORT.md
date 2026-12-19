# Fracture gate: REJECTED

Execution v20261116_03;2026-11-16. Python3.12.14; MATLAB 26.1.0.3346908 (R2026a) Update 5; historical native ANSYS2026R1 Build26.1. Inputs and hashes: NATIVE_EVIDENCE_MANIFEST.json, ATTEMPT_VARIANTS.csv and TRANSFER_CHECK.json.


Native CINT reported unsupported hydrostatic surface elements in the first attempt; the pressure-equivalent reanalysis then crossed material domains and modified contours at the FE boundary. Its raw SIF/J values remain rejected. Displacement equivalence does not qualify fracture extraction. ModeII/III traction-free trials also need contact/nonpenetration reanalysis. No new fracture, contact, propagation or damage solve was launched in this provenance increment.

A homogeneous capsule-free 3D reference must qualify crack-front axes, signed mode components and contour stability first. For the near-capsule state, export actual contour element sets and reject any heterogeneous domain before reanalysis. Shell/matrix/interface rupture requires compatible strength, toughness and traction-separation data, loading history, rates and uncertainties. Those target data remain OPEN.

Native read-only follow-up: native_contour_listing A01 POST1 rejected five CINT commands; A02 PREP7 recovered definitions with zero warnings and unchanged original DB/RST hashes. Activated element lists were empty in the saved database. This is METADATA_ONLY, not domain reconstruction or repaired SIF/J. Instrument the next approved homogeneous benchmark solution to persist activated contour element IDs, local axes and material IDs before attempting admission.
