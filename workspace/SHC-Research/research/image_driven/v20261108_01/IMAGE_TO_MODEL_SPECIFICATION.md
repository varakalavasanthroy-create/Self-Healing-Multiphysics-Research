# Image-guided structural and Fluent specification

Execution:image_driven_20261108_01. Date:2026-11-08T17:42:10.104183+00:00. Software:existing Python3.12/MATLABR2026a/ANSYS2026R1; actual constants and input hashes in the adjacent registers.

The user approved using existing documented dimensions and treating the pictures as conceptual. Photos1and2 show the same three fracture modes, not six independent load cases. Photo3 is a mechanism illustration, not a scaled micrograph, geometry measurement, rupture test or formulation approval. Original source/DOI is unverified; retain USER_PHOTO references until attribution is established.

Coordinates: x=crack advance, y=crack-face normal, z=crack-front tangent. ModeI imposes opening relative displacement alongy; ModeII sliding alongx; ModeIII tearing alongz. Preserve positive/negative face conventions and constrain rigid motion without suppressing the intended mode. Existing capsule-free near-tip native modeI/II/IIImodels are mapped in MODE_TO_ANSYS_MAPPING.csv with actual RST hashes and J comparisons. They are historical numerical benchmarks, not newly executed image-based capsule rupture.

The image-informed five-capsule geometry uses the existing D40.28um,t2.38um verification working point and historical density1e12/m3. A500x200x50um illustrative ROI follows from that density and declared aspect ratios; capsule positions are constructed, not measured from pixels. Volume fraction and nonoverlap are checked. The GEO file is prepared CAD source only; Gmsh/ANSYS import, conforming topology and meshing have not been executed. It is not the gross experimental specimen or the synthetic D180um elastic patch.

Photo3(a): cracked epoxy/intact capsules; compare penetration, debonding and deflection only with an approved interface/fracture model. Perfect bonding may serve an explicitly conditional intact elastic benchmark, but is not evidence of rupture. Never infer activation from an arbitrary shell-stress threshold.

Photo3(b): Fluent may receive actual connected crack aperture, rupture-neck geometry and finite core volume only after structural/handoff verification. The completed/pending steady-slit tests are separate benchmarks. A picture of released liquid does not justify an infinite supply, assumed contact angle, complete filling or a selected release fraction. ModeII/III shear does not automatically create a positive hydraulic aperture; contact/roughness/dilatancy require evidence.

Photo3(c): catalyst, grade, kinetics/rheology, adhesion and cure-dependent cohesive properties must be identified before predicting polymerized healing or mode-dependent fracture recovery. No catalyst or cure constant is extracted from these images. Virgin/healed Gc ratios remain separate from applied G and liquid-capacity ratios.

Required target gates: verified crack/capsule geometry; shell and interface failure data; physical activation observations; DCPD wetting/release/retention; approved chemistry; independent fracture measurements. Mesh and timestep studies are required for their respective spatial/transient questions. No image-inspired full-coupling or experimental-validation claim is made.
