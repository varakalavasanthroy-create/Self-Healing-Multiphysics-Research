# Workbench multiphysics campaign

Execution recorded on 18 November 2026. Workbench, Mechanical and Fluent are 2026 R1. Numerical reference evaluation used MATLAB R2026a Update 5 through the installed local MATLAB MCP server and Python readback of the native solver result.

## New Mechanical benchmark

The Workbench project contains separate Hertz N08 and cracked-prism H3 Static Structural systems, with real meshes linked from their External Model sources. The H3 material was explicitly assigned to the imported 3.4 GPa, Poisson ratio 0.35 material. Workbench silently generated penalty enforcement for the imported CONTA175 contact. The project restores the archived pure Lagrange contact, sparse equation solver, convergence reference and substeps with a Mechanical Commands object. The transfer checker matched 17,917 node IDs, 15,552 solids, 324 oriented targets, 342 point contacts and all significant terminal loads. The largest coordinate difference was 4.45e-11 mm.

The unscoped contact result caused the first Mechanical request to fail before a solver launch. The two empty diagnostic objects offered no selectable imported contact rows. The retry retained the actual imported contact pair, acquired the shared solver lock and launched two local cores through Mechanical. Six converged result sets reached time 3. The run used the Academic Research license and completed in 80.996 s. Native warnings include inactive element-shape checking in the Workbench-generated deck and distributed sparse pivoting. The terminal comparison does not establish mesh quality or convergence for another geometry, and the terminal-only H3 configuration does not replace the archived full loading path.

| Quantity | Result | Scope |
| --- | ---: | --- |
| Opening error against the existing reference | 2.1520429% | Within the unchanged 20% criterion |
| Relative opening difference from prior H3 | 7.6130e-9 | Same geometry and terminal load |
| Peak paired opening | 491.226 nm | Terminal time 3 |
| Maximum total deformation | 0.890448 µm | Native Mechanical result |
| Maximum equivalent stress | 15.0086 MPa | Native Mechanical result |
| Applied force plus support-reaction norm | 7.142e-10 N | Native terminal balance |
| Closed point contacts | 11 | All at zero reference gap |
| Projected perimeter contact force | 118.57674 µN | Rejected against 10 µN |
| Projected force on positive reference-gap points | 0 N | Terminal manufactured fixture |

The Mechanical RST lacks EMN/EMS. The ECT status and signed penetration slots were checked against all 342 archived CONTA175 records. Contact element ENF forces projected onto negative global Y reproduced the archived normal-force total to within 1.5e-12 N on the same archived state. The resulting Workbench projection is within about 0.00027% of the archived 118.57705 µN. The point-force per basis area uses an effective nodal basis pressure. The terminal nominal penetration was zero at the precision of the native ECT record. The archived three coarse contacts and the 11 H3 contacts refer to different discretizations.

## Scoped analytical and CFD evidence

MATLAB MCP independently obtained the new prism opening norm and the Hertz analytical normal load of 0.04132953 N with 49.33350 MPa peak pressure for the archived parameters. The 99.85% failure belongs to an earlier Hertz model. The exact-arc Stage 6C6 native correction and mesh results are archived. The Workbench CDB conversion imported only the N08 substrate and represented the source pilot separately in Imported Rigid Remote Connectors. The exact TARGE169 CARC and unilateral CONTA172 pair did not translate into a Mechanical Contact Region. Workbench Hertz remains a preparation model.

Independent HDF5 inspection recovered 14,981 finite cell records of pressure and phase volume fraction from the prescribed-opening A02 terminal case. The liquid fraction is 0 to 1, with cell gauge pressure from −4,843.51 to 899.44 Pa. Its archived endpoint is 9 µs at a 7.5 ns step. The hash-pinned native export records 0.012976 µm equivalent crack liquid length there. The separate archived 30 µs criterion is 4 µm and remains failed. The three-grid study stopped at step 13 after accepting 18 ns on the first mesh. The remaining levels have no matched converged endpoints.

Fluent 2026 R1 was launched in 2D double precision with one local process and reached its product-improvement consent dialog. The saved solutions were read offline during the pending dialog. The Fluent MCP endpoint responded to a status query with no attached backend. This increment advanced no CFD timesteps.

## Admission

The original Stage 6 cylinder remains REJECTED at 12.7342%, 17.4857% and 55.1986% against 5% for each whole-patch norm. The revised suite remains PROPOSED_NOT_APPROVED. The Workbench result verifies the H3 transfer and reproduces the terminal response. The perimeter-force criterion and contact-compatible local 3D fracture extraction remain unresolved. Stage 6D and Stage 7 are blocked.

The G01 Mode I 1.5 GPa native RST and native POST1 displacement export were reopened. The direct reader's coupled displacement array conflicted with the prescribed value during an exploratory read. The final figure uses the native POST1 export and matches the −5 nm prescribed component at node 1. The model's archived maximum crack separation is 8.32006 nm across 836 paired faces, with no core connection. The project contains four historical conditionally solved capsule IDs and 236 blocked candidates. Zero capsule cases are physically fracture-qualified, rupture-qualified, admitted to production Fluent, or experimentally validated. The 240-row registry is byte-identical to the historical source.
