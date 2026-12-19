function [objective, metrics] = designObjective(designVector, cfg, options)
%DESIGNOBJECTIVE Engineering objective for the capsule design problem.
%   [OBJECTIVE, METRICS] = DESIGNOBJECTIVE(X, CFG) evaluates a candidate design
%   X = [capsule diameter, shell thickness, number density] and returns the
%   scalarised objective together with the underlying metrics.
%
%   The design must strike a balance rather than maximise one quantity. A shell
%   thin enough to rupture readily is also a shell that survives processing
%   poorly; a capsule population dense enough to guarantee coverage also
%   degrades the matrix it is embedded in. The objective therefore rewards
%   healing coverage and rupture reliability while penalising capsule volume
%   fraction, with the mechanical-integrity constraint handled separately.
    arguments
        designVector (1,:) double
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.CoverageWeight (1,1) double = 1.0
        options.RuptureWeight (1,1) double = 0.6
        options.VolumeFractionWeight (1,1) double = 0.8
        options.TargetVolumeFraction (1,1) double = 0.05
    end
    diameter = designVector(1);
    thickness = designVector(2);
    numberDensity = designVector(3);

    local = cfg;
    local.capsuleDiameter = diameter;
    % Reject candidates outside the declared coupled design domain; never clip geometry.
    guardRequire(thickness >= 0.006*diameter && thickness <= 0.225*diameter, ...
        "designObjective: infeasible geometry; require .006D <= h <= .225D");
    local.shellThickness = thickness;
    local.numberDensity = numberDensity;
    local = validate(local);

    thicknessRatio = local.shellThickness/local.capsuleOuterRadius;
    coefficient = shellStressCoefficient(thicknessRatio, local);
    crackPlaneStress = local.stressIntensity/sqrt(2*pi*local.crackTipDistance);
    shellStress = coefficient*crackPlaneStress;

    referenceVolume = cfg.shellVolume;
    stressedVolume = local.shellVolume;
    strength = weibullSizeEffect(cfg.shellSigma0Nominal, cfg.shellWeibullMNominal, ...
        stressedVolume, referenceVolume);
    ruptureProbabilityValue = weibullFailure(shellStress, strength, cfg.shellWeibullMNominal);

    aperture = local.crackApertureScale*sqrt(local.crackFrontStart);
    fraction = releaseFraction(aperture, local.capsuleDiameter);
    transport = TransportModel(local, CoreVolume=local.coreVolume*fraction);
    fillLength = lengthOfVolume(transport, transport.availableVolume) - transport.frontStart;

    activatedPerArea = numberDensity*2*local.capsuleInnerRadius; % core breach required for release
    deliveredPerArea = activatedPerArea*ruptureProbabilityValue*fraction*local.coreVolume;
    targetMeanAperture = (2/3)*local.crackApertureScale* ...
        (local.crackMouthPosition^1.5-local.crackFrontStart^1.5)/ ...
        (local.crackMouthPosition-local.crackFrontStart);
    coverage = min(1, deliveredPerArea/targetMeanAperture);
    volumeFraction = numberDensity*4/3*pi*local.capsuleOuterRadius^3;

    metrics.diameter = diameter;
    metrics.thickness = local.shellThickness;
    metrics.thicknessRatio = thicknessRatio;
    metrics.numberDensity = numberDensity;
    metrics.shellStress = shellStress;
    metrics.strength = strength;
    metrics.ruptureProbability = ruptureProbabilityValue;
    metrics.releaseFraction = fraction;
    metrics.fillLength = fillLength;
    metrics.fillOverD = fillLength/local.capsuleDiameter;
    metrics.coverage = coverage;
    metrics.volumeFraction = volumeFraction;
    metrics.mechanicalIntegrity = NaN; % not inferred from volume fraction alone
    metrics.withinDeclaredVolumeEnvelope = volumeFraction <= 0.20;
    metrics.manufacturable = thicknessRatio > 0.03 && thicknessRatio < 0.35;

    objective = -(options.CoverageWeight*coverage + ...
        options.RuptureWeight*ruptureProbabilityValue) + ...
        options.VolumeFractionWeight*max(volumeFraction - options.TargetVolumeFraction, 0)/ ...
        options.TargetVolumeFraction;
end
