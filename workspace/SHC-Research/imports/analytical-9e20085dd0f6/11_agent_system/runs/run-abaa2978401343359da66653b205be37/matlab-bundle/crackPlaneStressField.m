function field = crackPlaneStressField(stressIntensity, distance, options)
%CRACKPLANESTRESSFIELD Mode-I crack-plane far-field stress p at a specified distance.
%   FIELD = CRACKPLANESTRESSFIELD(KI, R) evaluates the theta=0 (crack-plane)
%   special case of the Williams Mode-I asymptotic field,
%
%       p = KI / sqrt(2*pi*R)
%
%   i.e. the same physics as WILLIAMSCRACKFIELD(KI, R, 0, nu) restricted to the
%   crack plane. This is the standard input "p" consumed by
%   SHELLSTRESSCOEFFICIENT to give the exact scale-invariant reduction
%   sigma_1_max = coefficient(t/R) * p (see shellStressCoefficient.m).
%
%   STAGE 4 CORRECTION (addresses Stage 2 findings HI-03/HI-09, EQ-D20-COUPLE-01)
%   ---------------------------------------------------------------------------
%   This function replaces the inline calculation
%       distance = DistanceOverD*capsuleDiameter;
%       crackPlaneStress = stressIntensity/sqrt(2*pi*distance);
%   previously embedded directly in phase7/monteCarloHealingChain.m. The
%   physics and numerical result for the ORIGINAL single-fixed-distance usage
%   are UNCHANGED (see test_crackPlaneStressField.m regression check). What
%   changes:
%
%   1. EXPLICIT 2D-3D COUPLING DOCUMENTATION (Stage 2 finding HI-09). The
%      2D/axisymmetric Williams field (this function) drives the 3D
%      three-region shell-stress coefficient (shellStressCoefficient.m). This
%      is the standard micromechanics approximation of treating the remote
%      crack-tip field as locally uniform at the capsule's location -- the
%      same approximation implicit in the Eshelby-Mura equivalent-inclusion
%      method cited by this project's own literature evidence (D20/White et
%      al. 2001, Nature 409:794, Methods section: "Micromechanical modelling
%      with the aid of the Eshelby-Mura equivalent inclusion method... has
%      been used to study various aspects of the complex three-dimensional
%      interaction between a crack and a microcapsule"; also D02/Abdelghani
%      et al. 2021's Eshelby/Mura spherical-cavity treatment). It is valid
%      provided the capsule is far enough from the crack tip that its own
%      elastic perturbation does not feed back into the driving field --
%      quantified by the K-DOMINANCE CHECK below, not merely assumed.
%
%   2. K-DOMINANCE VALIDITY CHECK (Stage 2 finding, "K-dominant region audit").
%      A heuristic distance such as capsuleDistanceOverD*D is NOT treated as a
%      universal law (per the project's own instruction). FIELD.kDominant
%      reports whether the requested distance falls inside a defensible
%      K-dominant window: far enough from the tip that the singular term
%      dominates non-singular (T-stress) contributions, AND far enough from
%      the capsule that the capsule can be treated as a point perturber of
%      the field rather than a finite inclusion distorting it locally. Both
%      bounds are standard fracture-mechanics/micromechanics heuristics
%      (Irwin-type near-field validity, and "far field" for an equivalent
%      inclusion typically requires distance > ~2-3 capsule radii) -- reported
%      as a flag and a numeric margin, never as a hard pass/fail law.
%
%   3. PER-CAPSULE DISTANCE, NOT FORCED TO A SINGLE POPULATION-WIDE VALUE.
%      DISTANCE may be a vector (one value per sampled capsule). The previous
%      implementation applied exactly one nominal distance to the entire
%      Monte Carlo population; this function accepts a vector so a future,
%      evidence-backed per-capsule distance distribution can be substituted
%      without changing this function's contract. No such distribution is
%      introduced here -- no evidence exists for one, so the default calling
%      pattern (a single repeated nominal distance) is unchanged and this is
%      NOT a scientific claim that per-capsule distances are now modeled.
%
%   Traceability: EQ-D20-COUPLE-01 (this coupling), Doc_ID D20 (White et al.
%   2001) and D02 (Abdelghani et al. 2021) for the equivalent-inclusion
%   justification; underlying field equation is the same textbook LEFM result
%   audited KEEP in 02_scientific_audit/STAGE2_CODE_EQUATION_AUDIT.csv
%   (Williams Mode-I crack-tip field, phase3/williamsCrackField.m).
    arguments
        stressIntensity (1,1) double {mustBePositive}
        distance double {mustBePositive}
        options.CapsuleOuterRadius (1,1) double = NaN
        options.CharacteristicCrackLength (1,1) double = NaN
    end
    field.distance = distance;
    field.p = stressIntensity./sqrt(2*pi*distance);

    % --- K-dominance heuristic check (reported, not enforced as a hard error) ---
    field.kDominant = true(size(distance));
    field.kDominanceNote = "Not evaluated: CapsuleOuterRadius and/or CharacteristicCrackLength not supplied.";
    if ~isnan(options.CapsuleOuterRadius)
        nearFieldRatio = distance./options.CapsuleOuterRadius;
        tooCloseToCapsule = nearFieldRatio < 2;
        field.nearFieldRatio = nearFieldRatio;
        field.kDominant = field.kDominant & ~tooCloseToCapsule;
        field.kDominanceNote = "distance/capsuleOuterRadius >= 2 required for the far-field (point-perturber) approximation; heuristic, not a universal law.";
        if any(tooCloseToCapsule)
            field.kDominanceNote = field.kDominanceNote + " VIOLATED for " + ...
                string(sum(tooCloseToCapsule)) + " of " + string(numel(distance)) + " sample(s).";
        end
    end
    if ~isnan(options.CharacteristicCrackLength)
        farFieldRatio = distance./options.CharacteristicCrackLength;
        tooFarFromTip = farFieldRatio > 0.1;
        field.farFieldRatio = farFieldRatio;
        field.kDominant = field.kDominant & ~tooFarFromTip;
    end
end
