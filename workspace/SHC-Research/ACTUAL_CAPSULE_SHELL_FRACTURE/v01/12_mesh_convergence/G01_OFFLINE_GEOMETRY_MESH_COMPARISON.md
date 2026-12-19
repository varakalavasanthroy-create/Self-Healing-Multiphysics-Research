# G01 mesh geometry verification

Three offline meshes use the same inherited G01 BREP, exact through-shell path, historical initial crack and separately scoped epoxy–PMMA interface. Local PMMA target sizes of 0.45, 0.225 and 0.15 µm change the near-path mesh while preserving the physical refinement region, outer sizing and matrix-path controls. The generated TET10 meshes have 180,952, 213,705 and 298,110 elements. The thin-wall sample crosses 10–13, 18–26 and 33–38 PMMA elements at ten physically matched near-path rays. That count reflects the sampled tetrahedral intersections. It does not establish uniform thickness layer counts or fracture process-zone resolution.

| Mesh | PMMA shell path area | Area error vs CAD | Inner-seam sagitta bound | Minimum minSICN |
| --- | ---: | ---: | ---: | ---: |
| Coarse | 54.258531 µm² | 0.000219% | 0.286924 nm | 0.149336 |
| Medium | 54.258442 µm² | 0.0000547% | 0.071731 nm | 0.116970 |
| Fine | 54.258426 µm² | 0.0000243% | 0.031880 nm | 0.107028 |

All mesh elements have positive Gmsh minSICN. The worsening minimum remains relevant to a nonlinear solve. The geometric cavity faces have straight midsides and their enclosed volume is about 0.197% below exact spherical volume at each mesh level. The local seam refinement controls the circular-edge sagitta while the larger cavity surfaces retain the same outside sizing. The cavity-volume error is geometric. The native analysis needs a mesh-specific undeformed volume and consistent checks of the increment, initial absolute pressure, native hydrostatic volume and pressure work. The arc sagitta bounds reference geometry only.

For scientific mesh qualification, independently compute the length scale of each admitted cohesive law from its material, mode and formulation. Confirm local element sizes across the active process zone for epoxy, PMMA and the curved interface. Preserve identical independent fracture and cavity criteria across refinement. Compare initiated load and location, damage advance, energy dissipation, signed aperture and liquid pressure response at matched physical configurations. Preserve the unchanged shape and face applicability checks throughout. The geometry metrics in the accompanying CSV do not specify numerical acceptance criteria for fracture or rupture.

The actual meshes carry a connected candidate face adjacency from the inner cavity through PMMA and into the pre-existing epoxy crack. The manufactured aperture-mask tests detect this route in all three meshes and deny it when shell faces, matrix faces or either entrance fail the aperture gate. They also reject faces meeting at a single point. Each certified face would need a solved gap interval whose lower limit is positive across the entire face and its bounds. The solver guards additionally require qualified physical failure, real pressure-volume response, an admissible wetted wall representation and fluid-domain verification before release. No native deformed gap was used in this geometry comparison.

Evidence appears in `G01_OFFLINE_GEOMETRY_MESH_COMPARISON.csv`, the three `../07_mesh/*/MESH_VERIFICATION.json` files, `../07_mesh/INNER_CAVITY_SEAM_VERIFICATION.json` and `../07_mesh/HYDRAULIC_TOPOLOGY_MANUFACTURED_TESTS.json`.
