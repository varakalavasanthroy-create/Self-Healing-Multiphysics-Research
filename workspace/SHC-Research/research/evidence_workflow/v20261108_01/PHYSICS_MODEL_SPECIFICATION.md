Execution: `evidence_workflow_20261108_01`. Date: 2026-11-08 (Asia/Calcutta). Software: existing Python 3.12 / MATLAB R2026a / ANSYS 2026R1; exact runtime versions in run records. Inputs: three retained primary full texts and the preserved, uncalibrated intact-capsule verification fixture.

# Physics specification and adoption gate

The initial scientific question is whether the existing intact concentric spherical-shell analytical solution and its static liquid-core closure agree with a matching finite-domain axisymmetric elastic cell. This is numerical verification of an idealization, not a prediction of crack-triggered rupture or a periodic RVE homogenization calculation.

Research comes first: three identified original full texts and their authorized acquisition, original checksums, exact quotes, locations and target applicability must validate before MATLAB begins. McDonald2019 provides an activation-observation method for UF/resin-solvent capsules; Stajcic2025 provides PMMA/DCPD-containing fibres and a prepared solvent ratio; Madbouly2025 provides formulation-specific rheokinetics. None establishes the target PMMA/DCPD/epoxy formulation. See sources/accepted_evidence.json and sources/paper_review.json.

## Governing model and derivation

Ri=Ro-t; Vcore=4*pi*Ri^3/3; Vshell=4*pi*(Ro^3-Ri^3)/3. Lengths are metres, volumes m3; require 0<Ri<Ro. Volume additivity and limiting geometry are checked independently. These are Euclidean derivations, not equations recovered from papers with missing mathematics.

For the intact solid regions, small-strain isotropic elasticity uses epsilon=(grad(u)+grad(u)^T)/2, sigma=2*mu*epsilon+lambda*tr(epsilon)*I and div(sigma)=0. E and nu determine mu=E/[2(1+nu)] and lambda=E*nu/[(1+nu)(1-2nu)]. The analytical solution is the preserved threeRegionCapsule kernel and its corrected_model dependencies. Tensile-positive Cauchy stresses are in Pa, displacements m. The interface assumes continuous traction and displacement at shell/matrix and normal pressure with zero shear at the liquid wall. Static fluid pressure is uniform; volume compatibility uses the preserved finite liquid bulk modulus. Initial absolute pressure/cavitation are unknown, so a tensile gauge state is not a proven attainable liquid condition.

The incident stress tensor diag(p,p,2*nu_matrix*p), p=KI_reference/sqrt(2*pi*standoff), supplies a spatially uniform loading fixture. It is NOT a simulated propagating crack tip. The axisymmetric FE domain is a 40Ro single-inclusion cell. Hydrostatic and deviatoric elastic solutions are superposed using the existing v3 generator's self-consistent pressure/volume closure. No damage, cohesive contact, rupture neck, fluid release or chemistry is activated.

## Numerical inputs and provenance

Ro=20.14um; Ri=17.76um; matrix E=3.4GPa, nu=.35; shell E=3.12GPa, nu=.37; core bulk modulus=1.5GPa. All are retained historical verification working points for this benchmark. They are not an experimentally paired target capsule. The Peng2020 extraction reports pooled shell modulus and different size/thickness groupings, and its equations are missing. Do not relabel the current fixture as exact observed morphology, target shell strength or measured DCPD compressibility.

## Selection and acceptance

The user explicitly requested an elastic baseline; this documented existing law is used only for that conditional question. Agents cannot approve a new law. Unsupported yield/fracture/cohesive/Weibull/kinetic parameters require a separately hash-bound human review and source/measurement record before scientific adoption.

MATLAB first checks linearity, zero load, finite values, spherical volume, interface traction/displacement and liquid volume compatibility. Then three fixed FE meshes are run sequentially with <=2 CPU threads, 8GiB available-RAM reserve, 20GiB disk reserve and the existing Prefect concurrency slot. 1024MiB solver allocation is an initial allocation, not a hard memory cap. Native MAPDL batch opens no new gRPC listener. PyDPF runs in-process and must read actual nonempty finite RST fields.

Fine-mesh analytical comparison thresholds declared before execution: displacement relative L2<=1%; centroid tensor RMS error<=2%; core pressure error<=0.5%; normalized liquid closure residual<=1e-8. Middle/fine discrete RMS displacement, discrete RMS stress and pressure changes<=2%. These observable-specific changes are not a proven asymptotic error bound; no invented Richardson order. Raw peak nodal stress is not a rupture criterion.

## Downstream physical gates

Crack-triggered rupture requires target shell statistics, crack/capsule interaction and competing debonding/penetration evidence. The intact-cell stress cannot supply those facts. CFD requires an approved verified opening/crack geometry, finite available fluid volume, target fluid viscosity/density/surface tension and contact angles, venting/initial gas state, plus mesh/time/mass checks. ROMP requires approved formulation and independent cure/rheology data; published G2 kinetics and solvent-containing G1 fibres are comparators only. Fracture recovery requires matched virgin/healed mode-specific measurements; etaK, etaG and etaSigma remain separate. Optimization remains gated by sufficient calibration and independent validation.

References: [McDonald et al.](https://doi.org/10.1038/s41598-019-54242-7), [Stajcic et al.](https://doi.org/10.3390/coatings15060727), [Madbouly et al.](https://doi.org/10.1021/acsomega.5c09864). Exact local passages and publisher/repository metadata are retained in sources/.
