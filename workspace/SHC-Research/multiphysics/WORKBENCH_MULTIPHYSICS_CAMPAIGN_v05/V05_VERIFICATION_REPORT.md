# V05 verification of G01 Mode I and the Fluent capillary interface

## Coupled G01 Mode I

The archived G01 L1 mesh was reused for the stationary test. It has 254,589 physical nodes, 175,663 SOLID187 tetrahedra and a coupled 1.5 GPa HSFLD242 cavity. The baseline front-adjacent median longest edge decreased from 3.668 µm on L0 to 2.438 µm on L1. The matched perturbations moved only epoxy mesh coordinates, maintained positive shape orientation and preserved the native shell, cavity, loading and topology. The lowest affected-element determinant ratio was 0.9308. The nearest remaining axial clearance to the shell was 5.801 µm for the largest positive advance. [Mesh measurements](G01_L0_L1_MESH_TRANSITION.csv) · [Frozen input plan](G01_L1_AREA_PLAN.json)

All four Workbench L1 solves converged. Native reaction imbalance remained below 1.8 × 10⁻¹⁸ N in the prescribed direction. The signed terminal physical gap was nonnegative over the continuous finite-element face representation of each variant. The existing V04 fixed-crack evidence remains valid for its four saved equilibria and their interpolants. [Native equilibria and terminal gap checks](G01_L1_NATIVE_AREA.json)

| Quantity | ±200 nm | ±100 nm |
| --- | ---: | ---: |
| Actual one-face area difference, m² | 9.14290 × 10⁻¹² | 4.57145 × 10⁻¹² |
| Re-equilibrated stationary energy release, J/m² | 8.48045371 × 10⁻⁴ | 8.48037804 × 10⁻⁴ |
| Difference from fixed-field calculation | 0.0847% | 0.0291% |
| Difference from reaction half-work derivative | 0.00425% | 0.00410% |

The same ±200 nm test changes by 1.919% from L0 to L1. Halving the advance on L1 changes the result by 0.000892%. The sealed liquid term contributes approximately −4.381 × 10⁻⁵ J/m² on L1. All comparisons passed the predeclared 5% internal diagnostic limit. These are measured numerical sensitivities. A two-mesh comparison leaves the asymptotic discretization error unbounded. [Paired-energy comparison](G01_NATIVE_MESH_AMPLITUDE_COMPARISON.png) · [Independent MATLAB calculation](MATLAB_V05_EVIDENCE.md)

The L1 primary along-front window estimate spans 4.745 × 10⁻⁴ to 8.481 × 10⁻⁴ J/m². The largest observed L0/L1 difference is 1.871% in the primary windows and 3.183% across the studied support choices. Window estimates exclude end regions. Direct reconstructed face traction retains a 0.945 MPa RMS residual within 1 µm of the L1 front. Farther out, the 2–3 µm band improved from 0.333 to 0.0521 MPa. The fine weak-force residual is 1.48 × 10⁻¹¹ relative to incident patch forces. Elementwise equilibrium explains how the finite-element interior energy derivative can be consistent despite imperfect strong traction recovery. A crack-opening asymptotic check still produces radius-dependent apparent (G) and values about 12% below the central window estimate. This limits the proposed method to finite-window stationary energy for open Mode I. [Local fracture review](G01_LOCAL_FRACTURE_AND_ADMISSION_REVIEW.md) · [Along-front distribution](G01_ALONG_FRONT_WINDOW_J.png)

## Circular capillary benchmark

Two same-mesh tests used geometrically integrated liquid volume fractions. Starting with a uniform pressure and starting with the Young–Laplace jump produced the same 9.955% error to reported precision. Their terminal pressure jumps differed by about 0.000032 Pa. The terminal volume fraction, curvature and signed face-flux arrays agree bitwise. The original fractional Fluent patch differs from the exact integrated liquid area by only 0.05786%. The pressure bias survives both independently controlled initialization changes.

Local annular refinement from 14,981 to 15,905 cells reduced the terminal pressure-jump error from 9.955% to 4.794% against the 1066.667 Pa 2D reference. Its termination continuity was 9.1291 × 10⁻⁶ and liquid closure error was 1.46 × 10⁻¹⁶ relative. Its maximum speed rose from 8.895 × 10⁻⁵ to 2.964 × 10⁻⁴ m/s and native curvature RMS relative error increased from 10.79% to 14.12%. The matched endpoint passes the original bulk-pressure diagnostic, while local curvature and parasitic current remain mesh-sensitive. Modified Body Force Weighted interpolation on the original mesh gave 9.956% pressure error. [Independent CFD comparisons](FLUENT_CIRCLE_READBACK_ALL.json) · [Refined native pressure and flux](A03_CIRCULAR_REFINED_01/GEOMETRIC_PRESSURE_JUMP/EXECUTION.json)

## Qualified-checkpoint A03 trial

One level of native vent refinement split 172 original cells, yielding 15,497 active cells. The candidate restarted from the 15 ns checkpoint with the original physical boundary conditions and PRESTO! numerics. Grouping child cells by their actual original parent reproduced each parent area and phase fraction within 1.41 × 10⁻¹⁴. Total liquid inventory was identical to reported precision. [Native transfer receipt](A03_CONTINUATION_VENT_REFINEMENT_03/TRANSFER_RECEIPT.json)

The actual 16.5 ns endpoint **failed** at 1.7614 × 10⁻⁵ continuity after 400 nonlinear iterations, against the unchanged 1 × 10⁻⁵ limit. Momentum residuals were 1.2074 × 10⁻⁸ and 1.0968 × 10⁻⁸. Liquid inventory closure remained within 2.71 × 10⁻¹⁶ relative. The child-cell absolute vent defect reconstructed from native terminal flux and storage was 2.352 × 10⁻⁴ kg/s per metre. On the original parent support, opposing child defects cancel and the comparable aggregate drops from 7.516 × 10⁻⁷ to 6.334 × 10⁻⁷ kg/s per metre. This reconstruction uses terminal face flux. Explicit VOF subcycle-integrated flux is needed to distinguish transport-update imbalance from temporal flux sampling. The solver's continuity rejection independently holds. A03 remains qualified through 15 ns. [Native 16.5 ns result](A03_CONTINUATION_VENT_REFINEMENT_03/EXECUTION.json) · [Common-support mass comparison](A03_VENT_COMMON_SUPPORT_DEFECT.json) · [Fluent admission](FLUENT_V05_ADMISSION.json)

## Decision

The stationary-window verification supports proposing the open Mode I route at the tested 10 nm loading. Formal Stage 6D admission awaits explicit approval. Original Gate 6A remains rejected. Pointwise fracture, active contact, calibrated crack growth, shell rupture and physical transport require their own evidence. The case registry retains 240 identities and four historical conditional structural cases. There are zero physically fracture-qualified capsule cases, zero qualified ruptures and zero production Fluent admissions. Experimental validation is absent. [Status and dependencies](SCIENTIFIC_ADMISSION_STATUS.json) · [Material evidence](MATLAB_EPOXY_FRACTURE_PROVENANCE.md)
