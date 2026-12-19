function result = ruptureProbability(maxPrincipalStress, cfg, options)
%RUPTUREPROBABILITY Rupture probability band over the uncalibrated Weibull space.
%   RESULT = RUPTUREPROBABILITY(SIGMA1, CFG) returns the interval of rupture
%   probabilities spanned by the admissible characteristic strength and Weibull
%   modulus, together with the nominal value at the band centres.
%
%   This is deliberately a BAND and never a single number. Both sigma0 (DG-01)
%   and m (DG-02) are unmeasured for PMMA microcapsule shells. Reporting one
%   probability would present a sensitivity study as a prediction.
%
%   Characteristic stress sigma0 is not a deterministic fracture threshold.
%   At uniform reference-volume stress sigma0 the Weibull probability is
%   1-exp(-1). A separate deterministic strength requires separate calibration.
    arguments
        maxPrincipalStress double
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.StressedVolume (1,1) double = NaN
        options.ReferenceVolume (1,1) double = NaN
        options.ApplySizeEffect (1,1) logical = false
    end
    strengthRange = cfg.shellSigma0Range;
    modulusRange = cfg.shellWeibullMRange;
    strengths = [strengthRange(1), cfg.shellSigma0Nominal, strengthRange(2)];
    moduli = [modulusRange(1), cfg.shellWeibullMNominal, modulusRange(2)];

    if options.ApplySizeEffect
        guardRequire(~isnan(options.StressedVolume) && ~isnan(options.ReferenceVolume), ...
            "ruptureProbability: size effect needs StressedVolume and ReferenceVolume");
    end

    corners = zeros(numel(strengths)*numel(moduli), numel(maxPrincipalStress));
    row = 0;
    strengthUsed = zeros(size(corners, 1), 1);
    modulusUsed = zeros(size(corners, 1), 1);
    for i = 1:numel(strengths)
        for j = 1:numel(moduli)
            row = row + 1;
            strength = strengths(i);
            if options.ApplySizeEffect
                strength = weibullSizeEffect(strength, moduli(j), ...
                    options.StressedVolume, options.ReferenceVolume);
            end
            corners(row, :) = weibullFailure(maxPrincipalStress, strength, moduli(j));
            strengthUsed(row) = strength;
            modulusUsed(row) = moduli(j);
        end
    end

    result.stress = maxPrincipalStress;
    result.lower = min(corners, [], 1);
    result.upper = max(corners, [], 1);
    nominalStrength = cfg.shellSigma0Nominal;
    if options.ApplySizeEffect
        nominalStrength = weibullSizeEffect(nominalStrength, cfg.shellWeibullMNominal, ...
            options.StressedVolume, options.ReferenceVolume);
    end
    result.nominal = weibullFailure(maxPrincipalStress, nominalStrength, cfg.shellWeibullMNominal);
    result.corners = corners;
    result.strengthUsed = strengthUsed;
    result.modulusUsed = modulusUsed;
    result.strengthRange = strengthRange;
    result.modulusRange = modulusRange;
    result.label = "SENSITIVITY BAND";
    result.dataGap = "DG-01 sigma0 and DG-02 m are UNMEASURED. This is a band, not a prediction.";
    result.characteristicStressProbability = -expm1(-1);
    result.deterministicStrength = cfg.shellDeterministicStrength;
    result.deterministicRupture = NaN;
    result.deterministicStatus = "NOT_CALIBRATED";
    if isfinite(cfg.shellDeterministicStrength)
        result.deterministicRupture = max(maxPrincipalStress(:)) >= cfg.shellDeterministicStrength;
        result.deterministicStatus = "CALIBRATION_INPUT_SUPPLIED";
    end
    result.regime = "Weibull sensitivity: sigma0 is the 63.2 percent reference-volume stress, not deterministic strength.";
end
