# G01 Stage7 native cohesive-integration study

Two native Workbench Mechanical specimen solves used the original epoxy-PMMA geometry, the retained196982SOLID187 elements and4824HSFLD242 cavity elements. Each of881 parent cohesive faces received16or64 conforming INTER204 children. Native constraint equations preserve the parent quadratic structural displacement field. These are separate integrations of one structural trial space.

| Native quantity at50nm |16children |64children |
|---|---:|---:|
|Cohesive-parent normal opening (pm)|94.6316418|94.5371137|
|Native sampled normal opening (pm)|82.1143292|88.201238|
|Native sampled traction (MPa)|31.99518|34.366896|
|Work-energy relative difference (%)|0.013708823|0.0137088202|
|Conditional absolute cavity pressure (kPa)|44.9507858|44.9507868|
|Native-minus-independent EOS pressure (Pa)|38.7265466|38.7265451|
|Nonzero native damage elements|0|0|

Every value above comes from the matching G01_COMPOSITE16_NATIVE_READBACK.json or G01_COMPOSITE64_NATIVE_READBACK.json state5. The full five-state comparison is NATIVE_INTEGRATION_COMPARISON.csv. Different integration-point locations are identified explicitly. G01_NATIVE_INTEGRATION_COMPARISON.png plots the actual saved states.

The onset is100.091912pm under the retained conditional ModeI-dominated cohesive law. Whole-face checks retain exact parent polynomial extrema, unsmoothed native fields and an independent Bernstein vector-norm certificate. The vector bound is sufficient for any unit local normal. It does not rely on a fixed spatial sampling grid.

The5% matched-quantity integration screen returnedTrue. This is a numerical comparison on the unchanged structural mesh. Structural mesh convergence, the prepared half-stiffness specimen comparison and unrestricted propagating-crack accuracy remain distinct requirements. Native zero damage is retained at its actual saved-state scope.

The isolated native CE coupon reproduced the directly prescribed16-child traction and separation exactly at reported precision. Its external-work relative difference was5.8234592449e-14. Independent actual MATLAB MCP calculations and Python polynomial integration both recover full local trace rank6 after subdivision. They are mathematical and numerical verification evidence.

The earlier one-triangle G01 result and the fixed-trace hotspot replay are preserved. Subdivision detected damage for that prescribed replay trace. The equilibrated specimen changes its displacement response after integration changes, so the replay is not a physical crack-growth prediction.

## Scientific admission

Physical Stage7 remains unqualified. The target epoxy batch, hardener, cure and matched fracture calibration remain unidentified. The39MPa and78.071691J/m2 epoxy law retains its conditional literature scope. The capsule remains PMMA. Thin-shell failure and curved epoxy-PMMA interface calibration remain open. The cavity retains its conditional sealed gas-liquid PV law,1.5GPa liquid bulk modulus,initial gas fraction1e-4 and initial absolute pressure101325Pa. These inputs are assumptions, not target measurements.

Original Gate6A remains REJECTED. Existing stationary10nm ModeI numerical admission remains in its established scope. No PMMA rupture, mechanically generated hydraulic breach, production Fluent release, cure, recovery or experimental validation is admitted. All240candidate records are preserved byte-for-byte.

## Applications, tools and security

The native solves used Workbench journals and Mechanical Solution.Solve(True), with supporting APDL command objects. Mechanical MCP installation and detached session diagnostics were actual calls. That MCP had no attached model backend, so the solves are attributed to Workbench automation. Actual MATLAB MCP, scientific evidence and local-agent MCP receipts are in matlab/ and tool_use/. Existing RTK, detached token-optimizer and immutable Axiom graph reads assisted navigation. No account usage-limit increase is claimed.

The existing shared byte-range lock,12GiB RAM and20GiB disk guards and two-core execution were retained. Native archives and result hashes are indexed in NATIVE_EXECUTION_MANIFEST.json. The security prompt interaction was refused by computer-control scope. No firewall settings, credentials or global application settings were changed. Prefect heavy-worker dispatch remains disabled while authentication is unqualified. Fluent was not launched by this Stage7 increment. Its last admitted A03 checkpoint remains15ns.

Native warnings include documented triangular degeneration, inactive shape checking, out-of-core storage and sparse pivoting. Solver convergence does not erase these warnings. Native pressure, gap and work checks retain their original limits. Storage recovery records in tool_use/ index verified inactive archives moved to D: and lossless NTFS compression. Native evidence was preserved.

## Reproducibility

Editable projects and archives remain on D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02/G01_COMPOSITE16 and G01_COMPOSITE64. The portable ZIP contains analysis workers, numerical fields, native contours, inventories, the preserved registry and hash manifests. Large native files are referenced by path,size andSHA256. Original source trees and credentials are excluded.

The read-only verify_evidence_package.py command checks ZIP CRC and every portable file hash. Its --native option additionally hashes the indexed large native files. It cannot launch a solver.
