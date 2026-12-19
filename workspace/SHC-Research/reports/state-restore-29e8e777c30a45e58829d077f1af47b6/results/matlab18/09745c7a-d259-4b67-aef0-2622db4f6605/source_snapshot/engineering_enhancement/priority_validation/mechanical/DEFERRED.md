# Mechanical validation deferred

Status: **DEFERRED_BY_USER — no ANSYS execution or new solver inputs.**

The user requested that ANSYS files and ANSYS validation be skipped until later. Work stopped after reading the existing framework and official command documentation. No new decks, meshes, case generators, solver-result CSVs or validation claims were produced. Existing framework files were not changed.

## Findings established before deferral

- The current capsule deck represents an intact concentric spherical capsule under a locally uniform **Mode I specialization**. It does not independently verify general Mode II/III capsule stresses or an explicit crack/capsule interaction.
- Its liquid core is represented by uniform pressure and a displacement-derived volume constraint. No shear-bearing liquid solid is required. Preserve that physical distinction in future work.
- The crack meshes deliberately duplicate the two slit faces behind the tip while sharing the straight tip line. The existing source applies manufactured LEFM displacements on the outer cylinder and both end planes; these are prescribed-end benchmarks, not free specimen surfaces.
- The existing SOLID185 prism duplication (`K=L`, `O=P`) and enhanced strain option (`KEYOPT(2)=2`) have documented support. Their presence alone does not prove acceptable element quality or numerical convergence. [Official SOLID185 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_elem/Hlp_E_SOLID185.html).
- `CINT,TYPE,SIFS,2` selects plane-strain auxiliary fields over the full front. Extended `*GET,CINT,...,DTYPE,K1/K2/K3/JINT` retrieval has documented support. [Official CINT reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_CINT.html), [official *GET reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_GET.html).
- **Future input correction:** the existing crack generator supplies a normal but no explicit crack-assist extension direction. Add a reviewed `CINT,EDIR,COMP,1,0,0` to each relevant CINT object for the stated positive-X extension convention, then inspect `CINT,PLOT` and signed mode controls in the installed release. The command reference warns that the normal/front tangent can leave inward versus outward extension ambiguous. This is a recommendation; no deck was edited or solver-tested.
- The axisymmetric PLANE183 option is documented, and nodal forces use the full 360-degree convention. The existing force integration includes the corresponding `2*pi*X` factor. [Official PLANE183 reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_elem/Hlp_E_PLANE183.html).
- `ETABLE` component stress output averages element contributions. Such values must not be presented as integration-point maxima or interface traction-continuity evidence. [Official ETABLE reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_ETABLE.html).
- `CHECK,ESEL` changes element selection. Existing generated code restores `ALLSEL,ALL` afterward. [Official CHECK reference](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_cmd/Hlp_C_CHECK.html).

## Future acceptance boundary

Actual Mechanical verification remains pending. It requires an available licensed solver, archived solver provenance and diagnostics, mesh/domain/front-length studies, signed mode checks, and a homogeneous interior contour plateau. For isotropic plane strain, compare signed K components and `G=(KI^2+KII^2)/Eprime+KIII^2/(2*mu)`, with `Eprime=E/(1-nu^2)`. The Mode III energy coefficient must retain its factor of two.

General uniform-tensor capsule verification would require a converged pressure-only-core FE response under hydrostatic and deviatoric basis loads, with rotations and tensor superposition evaluated at common spatial points before principal stresses are computed. A single Mode I capsule deck cannot establish that result. Neither numerical verification nor experimental validation has been completed here.

No MATLAB, Mechanical, MAPDL or Fluent process was launched during this deferred audit. No new Python checks were run. The parent's installation inspection found only `Shared Files` under the inspected ANSYS installation location; this audit did not establish that every remote or nonstandard solver location is unavailable.
