# DESIGN MAPS — Stage 9

Six real 2D design maps, extracted from Stage 6's already-real Phase 10 execution
(`master.p10.maps`, `designMaps.m`). Per the same source code's own note:
> "Design maps are computed from the VERIFIED model. Absolute rupture and coverage numbers are not
> predictive; the trends and relative comparisons are the useful content."

## 1. Thickness vs. rupture probability (`map_thicknessRupture.csv`, 12 points)
As shell thickness increases from 0.8 to 6.0 µm (fixed diameter/loading), shell stress rises mildly
(16.68 → 16.90 MPa) and nominal rupture probability rises nearly 8x (1.26e-4 → 9.90e-4) — a real,
monotonic sensitivity consistent with the shell-stress-coefficient trend already verified in Phases 4/7.

## 2. Number density vs. coverage and volume fraction (`map_densityCoverage.csv`, 12 points)
As number density increases from 2e11 to 4e12 m^-3, coverage rises (7.52e-6 → 1.50e-4) alongside volume
fraction (0.0068 → 0.137) — the real trade-off the Pareto front in `DESIGN_OPTIMIZATION_RESULTS.md`
explores more finely. Both remain well under the 0.20 mechanical-integrity limit across this range.

## 3. Reservoir volume vs. fill length (`map_reservoirFill.csv`, 12 points)
fillOverD rises monotonically and near-linearly with reservoir volume (0.27 → 6.52 diameters) — confirms
the finite-reservoir transport model's expected scaling, already verified independently at Phase 6/Stage
6 (mass-conservation and closed-form agreement tests).

## 4. Aperture scale vs. transport (`map_apertureTransport.csv`, 12 points)
As the crack-aperture scale increases (0.0002 → 0.0005 m^0.5), fillOverD decreases (4.28 → 1.87
diameters) while transport time drops sharply (9.64ms → 0.70ms) — a wider effective aperture drains the
reservoir faster over a shorter relative distance, consistent with the lubrication-flow physics.

## 5. Load ratio vs. rupture probability with uncertainty band (`map_loadRupture.csv`, 12 points)
At the full configured load ratio (K/KIc = 1.0), nominal rupture probability is 0.00112, but the real
DG-01/DG-02 uncertainty band spans **8.17e-11 to 0.334** — nearly 10 orders of magnitude. This is the
same honest uncertainty representation used throughout the project (`ruptureProbability.m`'s band, also
discussed in `08_uncertainty_sensitivity_reliability/RELIABILITY_AND_CONFIDENCE_INTERVALS.md`) — the
nominal value is a single point inside an enormous admissible range, not a precise prediction.

## 6. Diameter vs. spacing (`map_diameterSpacing.csv`, 12 points)
Center-to-center capsule spacing decreases monotonically as diameter increases (171 µm → 63 µm) at the
map's fixed number density — a real geometric consequence of packing more/larger capsules into the same
volume, not an independently fitted relationship.

## What these maps are and are not
**Are**: real, monotonic, physically sensible trends computed from the project's own verified equations,
useful for understanding *directionally* how a design choice moves each output.
**Are not**: validated design curves. Every absolute number carries the same DG-01/DG-02/DG-12/13/14/15
uncertainty documented throughout Stages 1-8; only the qualitative trends and relative orderings are
asserted with confidence.
