# Stage5 source audit

Execution stage5_20261116_05;2026-11-16. The711 Stage4 sealed files and archive CRC were verified without modifying prior evidence. STAGE4_REAUDIT.json independently recomputes the Stage4 native SIF/J errors using per-case K,E,nu and sampled native fracture.csv;26 attempts and12 family/mesh conditions are distinct from four historical conditional capsule IDs. All255 backup and255 live-source hashes match. Two historical optimizer exclusions remain EXCLUDED. No old PASS was inherited as a new fracture qualification.

Reference identity: A analytical infinite leading Williams field; B that field prescribed at cylinder/end boundaries; C actual FE displacement/stress RST solution; D native CINT J/SIF; E new FE-interpolated domain J; F no experimental measurement. A and B are deliberately linked, and D/E share solution C. This is mathematical/numerical verification, not independent physical validation.

Dependency finding: Stage4 SOLID185 KEYOPT(2)=2 uses enhanced internal strain modes unavailable in nodal displacements. Ordinary HEX8 gradients can be reconstructed but cannot silently stand in for native enhanced integration-point strain. Native stored element stresses and ENG energy/volume will be extracted and compared; equivalence remains a separate gate.

No new packages are installed. Existing Python3.12, NumPy, SciPy, PyMAPDL Reader and Matplotlib are used. Native tools are guarded if needed. Installed help availability and release-matched primary references are logged in the method/root-cause documents. Every Stage4 RST is read-only; exported new arrays use hashes pointing to those sources.
