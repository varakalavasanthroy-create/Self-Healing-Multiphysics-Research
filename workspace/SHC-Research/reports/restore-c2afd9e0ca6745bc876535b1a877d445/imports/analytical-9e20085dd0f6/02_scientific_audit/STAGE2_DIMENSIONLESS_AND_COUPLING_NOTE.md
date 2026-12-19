# STAGE 2 EXTENSION — DIMENSIONLESS-NUMBER CHECK AND 2D/3D COUPLING NOTE

## Independent Capillary-number check (transport regime validity)

Using the project's own `crackApertureScale` (3.676955e-4 m^0.5) and `crackFrontStart` (201e-6 m) from `parameterEvidenceTable.m`, with the sensitivity-range fluid properties (viscosity 3-15 mPa·s, surface tension 30 mN/m):

```
mobility A = gamma*k/(12*mu)
characteristic velocity ~ A / sqrt(x0)
Ca = mu*v/gamma
```

Result: **Ca ≈ 0.0022, independent of viscosity** (mu algebraically cancels in this formulation — viscosity sets the timescale, not the capillary-vs-viscous force balance at the front). This independently confirms the model's own documented claim (`TransportModel.m` docstring: "the RATE stays capillary-driven and viscous-resisted" while "the EXTENT is reservoir-limited"). Ca ≪ 1 supports the lubrication-flow assumption (capillary forces dominate over viscous/inertial effects at the front) — a genuine, independent cross-check, not merely restating the code's own claim.

## 2D/3D formulation coupling point (new finding, not previously flagged)

`phase7/monteCarloHealingChain.m` computes the driving stress for shell rupture as:

```matlab
crackPlaneStress = cfg.stressIntensity/sqrt(2*pi*distance);   % 2D/axisymmetric K-field (Williams-type)
maxPrincipal = coefficient * crackPlaneStress;                  % coefficient from the 3D three-region shell solution
```

This couples a **2D asymptotic crack-tip field** (the same mathematical family as `williamsCrackField.m`) to a **3D three-region capsule-shell stress solution** (`shellStressCoefficient.m`, built on `threeRegionStressField.m`). Treating the remote crack-tip field as a locally uniform far-field stress feeding a 3D single-capsule solution is a standard and defensible simplification in micromechanics (it is, in effect, what the Eshelby-type equivalent-inclusion literature papers in this project's own corpus — D02, D08/D03 — also do), but **the code does not explicitly document this coupling assumption** the way it documents nearly everything else (contrast with `TransportModel.m`'s extensive docstring, or `outerSurfaceTraction.m`'s explicit historical-bug note). This is a genuine, if minor, documentation gap: a reader auditing this specific line would need external fracture-mechanics knowledge to recognize that a 2D field is being used to drive a 3D model, and why that is acceptable here (far-field stress at the capsule is well outside the capsule's own perturbation zone, so the local field can be treated as uniform).

**Recommendation for Stage 3/4:** add an explicit comment or docstring note at this coupling point analogous to the other modules' self-documentation style, and consider whether the `capsuleDistanceOverD` heuristic distance (Historical Issue HI-03/09) should be replaced with each capsule's own sampled position for a more geometrically self-consistent (though more expensive) Monte Carlo formulation. This is a modeling-choice recommendation, not a defect requiring immediate correction.
