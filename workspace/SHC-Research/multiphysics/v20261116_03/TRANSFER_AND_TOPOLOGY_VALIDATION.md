# Independent transfer screen

Execution v20261116_03;2026-11-16. Python3.12.14; MATLAB 26.1.0.3346908 (R2026a) Update 5; historical native ANSYS2026R1 Build26.1. Inputs and hashes: NATIVE_EVIDENCE_MANIFEST.json, ATTEMPT_VARIANTS.csv and TRANSFER_CHECK.json.


TRANSFER_CHECK.json records measured corner radii90/88.2um, shared crack-front x=-96um and actual shell-node ligament6.000078um. These are extracted from native-associated mesh and paired faces, not copied labels. Actual tetrahedral crack-void adjacency, positive volumes and closed boundary-edge incidence were checked. No mapped core region exists in this void: core-to-crack connectivity is NOT DEMONSTRATED, rather than inferred from a supplied boolean.

The new checker validates source and gate hashes against prior evidence manifests, computes face-sharing components and rejects unsupported native rupture-region mapping. It cannot admit a mesh merely because external booleans say true. Full curved-face correspondence, normals/contact masks, region seed mapping and damage-to-topology proof remain unimplemented and explicitly block admission. The legacy declaration-only checker is retained solely for regression tests. Four adverse3D tests cover connected/disconnected meshes, vertex-only contact, inversion and nonmanifold faces.
