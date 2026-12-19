function validity = finiteFieldValidity(cfg, options)
%FINITEFIELDVALIDITY Admissibility of the asymptotic crack-tip field at the capsule.
%   VALIDITY = FINITEFIELDVALIDITY(CFG) reports the checks that decide whether
%   the leading singular Williams term may be used as the far field for the
%   three-region capsule problem.
%
%   Three conditions must hold simultaneously
%     1  the capsule lies outside the crack-tip plastic zone
%     2  the capsule lies inside the K-dominant annulus
%     3  the field varies little across the capsule, so it can be treated as a
%        uniform far field for the inclusion problem
%
%   Condition 3 is quantified by the relative change of p across the capsule
%   diameter, which for p proportional to 1/sqrt(d) is approximately D/(2*d).
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.YieldStress (1,1) double {mustBePositive} = 80e6
        options.KDominanceFraction (1,1) double {mustBePositive} = 0.02
        options.CrackLength (1,1) double {mustBePositive} = 5e-3
        options.UniformityTolerance (1,1) double {mustBePositive} = 0.15
    end
    d = cfg.crackTipDistance;
    D = cfg.capsuleDiameter;
    KI = cfg.stressIntensity;

    % Irwin plane-strain plastic zone radius.
    plasticRadius = (1/(6*pi))*(KI/options.YieldStress)^2;
    kDominantOuter = options.KDominanceFraction*options.CrackLength;

    validity.distance = d;
    validity.distanceOverD = d/D;
    validity.plasticRadius = plasticRadius;
    validity.plasticRatio = d/plasticRadius;
    validity.outsidePlasticZone = d > 3*plasticRadius;
    validity.kDominantOuter = kDominantOuter;
    validity.insideKDominance = d < kDominantOuter;
    validity.fieldVariation = D/(2*d);
    validity.uniformFarField = validity.fieldVariation < options.UniformityTolerance;
    validity.geometricGuard = d/D > 1;
    validity.yieldStressNote = sprintf("Yield stress %.0f MPa is a DECLARED " + ...
        "SENSITIVITY INPUT for the plastic-zone estimate, not a measured property " + ...
        "of this epoxy.", options.YieldStress/1e6);
    validity.kDominanceNote = sprintf("K-dominance is tested against %.1f percent of the " + ...
        "crack length, a deliberately conservative fraction. Texts place the outer edge of " + ...
        "the K-dominant annulus anywhere between 2 and 10 percent of the crack length, so " + ...
        "this condition is a DECLARED SENSITIVITY CHOICE, not a sharp physical boundary. " + ...
        "At 10 percent the capsule at d = %.1f um would lie inside the annulus.", ...
        options.KDominanceFraction*100, d*1e6);

    conditions = ["outside the plastic zone", "inside the K-dominant annulus", ...
        "uniform far field across the capsule", "geometric guard d/D > 1"];
    satisfied = [validity.outsidePlasticZone, validity.insideKDominance, ...
        validity.uniformFarField, validity.geometricGuard];
    validity.conditions = conditions;
    validity.satisfied = satisfied;
    validity.failedConditions = conditions(~satisfied);
    validity.allSatisfied = all(satisfied);
    if validity.allSatisfied
        validity.verdict = "GREEN - asymptotic field admissible as the capsule far field";
    else
        validity.verdict = "AMBER - violated: " + strjoin(validity.failedConditions, "; ");
    end
end
