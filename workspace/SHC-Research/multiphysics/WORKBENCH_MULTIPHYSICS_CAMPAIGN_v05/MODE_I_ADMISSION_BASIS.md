# Scope of the G01 Mode I decision

## Prescribed tensile opening

The original cracked G01 epoxy cell, 180 µm shell outside diameter, 1.8 µm shell thickness, 1.5 GPa sealed liquid bulk modulus, and ~6 µm intact ligament remain the application model. The historical L0 and L1 meshes have a straight shared crack front and duplicated nodes behind it. The farther supports retain the prescribed relative displacement of 10 nm. The existing V04 nonpenetration certificate covers every saved L0 equilibrium and the piecewise linear interpolants of their recorded states. The L1 record verifies the unperturbed terminal state. Interpolation of stored fields places a bound on that representation of the path. Resolving any unrecorded nonlinear transition would require further states or a justified uniform bound. See [the V04 physical gap history](../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04/G01_PHYSICAL_GAP_HISTORY.json).

Reuse of the traction-free crack model for G01_C01_M1 is defensible within the specified fixed-crack low-displacement model and verified equilibrium states. A change in loading direction or range, applied crack-face pressure, geometry, contact state or constitutive response requires its own admissibility determination. Exact zero separation at shared front nodes is a topological constraint. The original closed-contact benchmark remains rejected with its original full-patch pressure criteria. The revised Mode I route requires explicit approval.

## Stationary fracture measure and precision

The four L1 decks use paired virtual reference meshes and the same boundary displacement and liquid constitutive law. The central stencil is

\[
G_{c,h}(a) = \frac{\Pi_{c,h}(-a)-\Pi_{c,h}(+a)}
 {A_{c,h}(+a)-A_{c,h}(-a)}.
\]

Here the subscript (c) indicates a particular front window and (h) indicates the baseline mesh. The displacement-controlled stationary energy is the sum of stored solid energy and sealed cavity energy from the calibrated numerical bulk parameter. Boundary actuator reactions are checked separately through half-work, the small-linearity check for these displacement states. There are no independent dead loads included in the paired decks. The one-face area is calculated from the actual displaced reference triangulation. For the primary window the virtual material extension is compactly supported in epoxy, avoiding the shell and cavity. The changed reference positions leave the bonded ligament and all native constitutive definitions in place. [ANSYS HSFLD242 Element Reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_elem/Hlp_E_HSFLD242.html) · [Parks, virtual crack extension and stiffness derivatives](https://ntrs.nasa.gov/citations/19750030856)

The provided checks distinguish a finite window average, energy derivative consistency, and a local pointwise fracture field. The one-face area convention prevents a factor-of-two error. The no-common-mode upper-scale calculation in MATLAB shows why absolute energy agreement alone cannot prove derivative accuracy. The directly observed difference of separate G estimates and the measured changes with mesh, stencil amplitude and spatial support diagnose the actual uncertainty. The fine-mesh comparison still lacks a formal asymptotic error estimate. 

The crack faces are traction free in the weak finite-element problem. One-sided reconstructed stress gives nonzero face traction, with the largest unresolved stresses concentrated near the front. The weak assembled residual at free nodes and the configurational-balance decomposition distinguish imperfect pointwise recovery from an applied physical crack-face pressure. Region-level verification uses fixed-field shape derivatives, multiple radial/axial support sizes, and re-equilibrated native central-window solves. The admitted numerical quantity, if approved, is only a weighted stationary energy-release measure for this intact low-load solution. Independent endpoint and pointwise mode decomposition remain separate questions.

## Physical growth gate

The engineering register labels the G01 matrix toughness fixture as assumed. The neat EPON 828/DETA values from the archived literature concern a specific formulation and cure. They can inform a conditional sensitivity calculation. Matching the target material and test conditions is required before using those values for G01 initiation. Cohesive propagation additionally needs calibrated traction and damage evolution and a verified process-zone discretization. Target shell and interface failure require distinct evidence. See [material provenance](MATLAB_EPOXY_FRACTURE_PROVENANCE.md).
