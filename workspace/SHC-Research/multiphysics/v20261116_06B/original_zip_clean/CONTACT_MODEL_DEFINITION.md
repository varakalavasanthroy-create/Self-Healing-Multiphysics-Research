# Homogeneous reference

Stage6 v20261116_06;2026-11-16; Python3.12; MAPDL2026R1 Build26.1. Inputs/hashes: NATIVE_EXECUTION_MANIFEST.json.

Capsule-free cracked cylinder radius1mm, depth2mm;768 SOLID185 elements;8 radial,24 angular,4 axial cells. Coincident opposing face nodes remain separate behind the shared front. Thirty-two CONTA174/TARGE170 pairs cover only cracked x<0 faces. Lower normals+Y and upper normals-Y; no intact-ligament contact. E3.4GPa,nu.35 are inherited conditional benchmark properties. Outer/end affine displacements uy=+/-0.001y; opening/compression respectively. No modal purity is claimed. Detailed native topology and fields remain in RST,manifest.json,pairing.json. No capsule core exists in this benchmark.

Syntax checked against official release261 CONTA174 reference: https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_CONTA174.html . Standalone installed full help was unavailable in prior audit; online primary fallback used. Native CONT:GAP is negative for open separation; PENE is positive penetration. Raw signs preserved; geometric jump independently includes initial coordinates. ETABLE values are element means, not nodal maxima. Source CSV header truncated by APDL; preserved raw, read with explicit seven-column schema, and exported with correct headers.
