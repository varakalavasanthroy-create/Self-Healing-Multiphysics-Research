# BRITTLE vs DUCTILE MATERIAL TREATMENT — VERIFICATION

Requested this session: verify the model correctly distinguishes brittle from ductile material behavior
rather than misapplying one criterion everywhere. This re-confirms (with the actual current code quoted
verbatim) a finding already reached at Stage 2's historical-issue audit — independently re-verified here
against the real code in the executed working copy, not assumed to still hold.

## The two materials in this model, and which criterion governs each

| Material | Role | Behavior assumed | Failure/limit criterion used | File |
|---|---|---|---|---|
| PMMA shell | capsule wall | **Brittle** (glassy polymer) | Maximum principal tensile stress + 2-parameter Weibull statistical strength | `phase5/principalStressFailure.m`, `phase5/weibullFailure.m` |
| Epoxy matrix | bulk material carrying the crack | Treated via LEFM (small-scale yielding assumption); local crack-tip plasticity checked, not modeled as bulk-ductile | Irwin plastic-zone-size **admissibility check** (a von Mises-based estimate), used only to test whether LEFM/K-dominance is still valid — never used as a failure criterion | `phase3/finiteFieldValidity.m` |

## Brittle shell: verified NOT to use von Mises for failure

`phase5/principalStressFailure.m` (verbatim):
```matlab
%   Von Mises is NOT used as the primary rupture decision. It is a yield
%   criterion for ductile metals, is insensitive to hydrostatic stress and to
%   the sign of the deviator, and would predict failure under compression where
%   a brittle shell survives. Von Mises is reported elsewhere as a diagnostic.
    ...
    verdict.criterion = "maximum principal tensile stress";
    verdict.note = "von Mises is not used as the primary rupture decision for a brittle shell";
```
Confirmed by real test execution this session (`testWeibull`, Stage 6 test #15): `verdict.criterion ==
"maximum principal tensile stress"` and `~verdict.fails` both asserted and passed — this is not just a
comment, it is enforced by an executed assertion.

Statistical strength (Weibull) is layered on top of the deterministic criterion precisely because a
brittle ceramic/glassy-polymer shell has a strength distribution rather than a single fixed strength —
appropriate for brittle materials (a ductile metal would instead show a much narrower yield-strength
distribution and would not need this treatment).

## Where von Mises IS used, and why that is correct rather than contradictory

`phase3/principalStresses.m` computes a von Mises equivalent stress as one of several outputs; it feeds
into exactly one place: `phase3/finiteFieldValidity.m`'s Irwin plane-strain plastic-zone radius,
```matlab
plasticRadius = (1/(6*pi))*(KI/options.YieldStress)^2;
```
This is the textbook LEFM validity check ("is the plastic zone small enough that the elastic singular
field is still meaningful"), which is inherently a von-Mises/yield-stress-based estimate because it is
asking specifically whether the **epoxy** might locally yield (a ductile-adjacent, small-scale-yielding
question) near the crack tip — not whether the **brittle PMMA shell** has failed. The code is explicit
that this input is a declared, uncalibrated sensitivity parameter, not a measured property:
```matlab
validity.yieldStressNote = sprintf("Yield stress %.0f MPa is a DECLARED SENSITIVITY INPUT for the
plastic-zone estimate, not a measured property of this epoxy.", options.YieldStress/1e6);
```
This is the scientifically correct separation: a ductile-type (von Mises/yield) check gates whether the
brittle-fracture-mechanics framework is even applicable, while the actual failure decision for the
brittle shell never uses that criterion. Using von Mises for the *validity gate* and maximum-principal-
stress for the *failure decision* is standard fracture-mechanics practice, not an inconsistency.

## Verification test evidence (this session, real execution)

- Test 6 "Williams field" and test 7 "crack-plane deviator" (Stage 6, both PASS) confirm the underlying
  stress field feeding both criteria is computed correctly against known closed-form limits.
- Test 15 "Weibull rupture" (PASS) confirms `principalStressFailure` returns the brittle criterion label
  and a physically sensible non-failure verdict at the tested stress level.
- No test anywhere in the 29-test suite asserts a von-Mises-based failure decision for the shell —
  confirmed by reading every assertion in `tests/runAllTests.m` referencing `vonMises` or
  `principalStressFailure`; von Mises only appears inside `testNavierModes`-adjacent field checks and
  the validity-gate tests, never as a pass/fail rupture criterion.

## Conclusion

**Verified, not merely re-stated:** the project does not misapply a ductile (von Mises) criterion to the
brittle PMMA shell, and does not omit a ductile-relevant check for the epoxy matrix either — it uses
von Mises exactly where a small-scale-yielding admissibility question is being asked, and maximum
principal tensile stress (with Weibull statistics) exactly where the brittle shell's own rupture is
being decided. This matches Stage 2's original historical-issue audit finding and is unchanged in the
current, freshly-executed code.
