function results = test_deliveredVolumeScalingVsD18()
%TEST_DELIVEREDVOLUMESCALINGVSD18 Emergent-scaling check against D18 (Rule et al. 2007).
%   D18's TEXTUALLY EXPLICIT finding (not a reconstructed formula -- this is
%   the one part of D18 that was read verbatim, not inferred from prose):
%   "The amount of liquid that microcapsules deliver to a crack face is shown
%   to scale linearly with microcapsule diameter for a given weight fraction
%   of capsules." (Rule, Sottos, White 2007, Polymer 48, Introduction.)
%
%   This test does NOT implement D18's own probability formula (that formula
%   was only reconstructed from prose in the Stage 1 evidence register, tagged
%   LOW confidence, and is deliberately NOT coded here as if verified -- see
%   02_scientific_audit/... EQ-D18-01). Instead it checks whether THIS
%   PROJECT'S OWN, already-audited (Stage 2: KEEP) functions -- the exact
%   encounter-probability formula and releaseFraction.m -- reproduce D18's
%   textually explicit scaling trend when composed together. This is a
%   consistency check against a literature-reported trend, not a new equation.
    projectRoot = "C:\Users\vasan\OneDrive\Desktop\self healinh\matlab\SelfHealingMicrocapsule_PHASE0_PHASE10_v2";
    addpath(genpath(projectRoot));

    cfg = ProjectConfig();
    thicknessRatio = cfg.shellThickness/cfg.capsuleDiameter;   % held fixed across D
    volumeFraction = cfg.numberDensity*(pi/6)*cfg.capsuleDiameter^3;  % implied by cfg at D_ref
    fixedAperture = cfg.crackApertureScale*sqrt(cfg.crackFrontStart);  % physical crack aperture, held fixed

    D = [20e-6, 30e-6, cfg.capsuleDiameter, 60e-6, 100e-6];
    deliveredVolumePerArea = zeros(size(D));
    for i = 1:numel(D)
        n = volumeFraction/((pi/6)*D(i)^3);           % number density at fixed volume fraction
        activatedPerArea = 2*(D(i)/2)*n;               % exact Poisson result, encounterProbability.m form
        thickness = thicknessRatio*D(i);
        coreDiameter = D(i) - 2*thickness;
        coreVolume = (pi/6)*coreDiameter^3;
        frac = releaseFraction(fixedAperture, D(i));   % ORIGINAL, unmodified project function
        deliveredVolumePerArea(i) = activatedPerArea*frac*coreVolume;
    end

    logD = log(D);
    logV = log(deliveredVolumePerArea);
    p = polyfit(logD, logV, 1);
    slope = p(1);

    results.D = D;
    results.deliveredVolumePerArea = deliveredVolumePerArea;
    results.logLogSlope = slope;
    results.literatureExpectedSlope = 1.0;   % D18: "scales linearly with microcapsule diameter"
    results.slopeDeviation = abs(slope - 1.0);
    % Generous tolerance: fixedAperture is held constant across D here (an
    % idealization -- real specimens would also vary aperture with D), so
    % exact slope=1 is not guaranteed; this reports the actual deviation
    % rather than asserting a pass/fail against an invented tolerance.
    results.note = "Reports actual emergent slope vs. D18's literature-stated linear " + ...
        "trend; deviation is informative, not a pass/fail gate, because the fixed-aperture " + ...
        "idealization here is not identical to D18's own experimental conditions.";
end
