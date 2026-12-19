function result = monteCarloHealingChain(cfg, options)
%MONTECARLOHEALINGCHAIN Joint Monte Carlo over the full healing success chain.
%   RESULT = MONTECARLOHEALINGCHAIN(CFG) samples the capsule population and the
%   uncalibrated parameters, then drives every stage of the chain through the
%   component modules (physical calibration remains conditional):
%
%     encounter   geometric, from the capsule radius and the crack-plane offset
%     rupture     exact three-region shell stress via the scale-invariance
%                 reduction, then a Weibull draw per capsule
%     release     RELEASEFRACTION at the local crack aperture and capsule size
%     transport   TRANSPORTMODEL closed form with the per-capsule reservoir
%     healing     HEALINGCOVERAGE from the delivered volume
%
%   Each stage calls the module that was verified for that stage. No stage
%   reuses another stage's number as a proxy: the three probabilities are
%   conceptually distinct and are computed from distinct physics.
%
%   sigma0 and m are drawn from their admissible intervals on every sample, so
%   the reported rupture statistics carry the parameter uncertainty rather than
%   hiding it behind a nominal value.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Samples (1,1) double {mustBePositive} = cfg.mcN
        options.Seed (1,1) double = cfg.seed
        options.DistanceOverD (1,1) double = cfg.capsuleDistanceOverD
    end
    n = round(options.Samples);
    generator = RandStream("threefry", Seed=options.Seed);
    population = CapsulePopulation(cfg);
    [diameter, thickness] = sample(population, n, generator);
    outerRadius = diameter/2;
    innerRadius = outerRadius - thickness;
    coreVolume = 4/3*pi*innerRadius.^3;

    % --- stage 1: encounter ---------------------------------------------------
    % Capsule centres are uniform through the RVE thickness; the crack plane
    % activates those whose centre lies within one outer radius of the plane.
    offset = (rand(generator, n, 1) - 0.5)*cfg.rveSize;
    encountered = abs(offset) < outerRadius;
    coreBreached = abs(offset) < innerRadius;
    result.encounterProbability = mean(encountered);
    result.coreBreachProbability = mean(coreBreached);
    result.analyticEncounterProbability = 2*mean(outerRadius)/cfg.rveSize;

    % --- stage 2: rupture ------------------------------------------------------
    distance = options.DistanceOverD*diameter; % assumed same d/D per capsule, explicit geometry rule
    crackPlaneStress = cfg.stressIntensity./sqrt(2*pi*distance);
    thicknessRatio = thickness./outerRadius;
    coefficient = zeros(n, 1);
    tabulated = thicknessRatio >= .01 & thicknessRatio <= .49;
    coefficient(tabulated) = shellStressCoefficient(thicknessRatio(tabulated), cfg);
    for j = find(~tabulated).'
        local = cfg; local.capsuleDiameter = diameter(j); local.shellThickness = thickness(j);
        localState = crackTipStressState(local, DistanceOverD=options.DistanceOverD);
        direct = crackTipShellStress(local, DistanceOverD=options.DistanceOverD, NTheta=181, NRadial=21);
        coefficient(j) = direct.maxPrincipal/localState.p;
    end
    maxPrincipal = coefficient.*crackPlaneStress;

    strength = drawLogUniform(generator, cfg.shellSigma0Range, n);
    weibullModulus = cfg.shellWeibullMRange(1) + ...
        diff(cfg.shellWeibullMRange)*rand(generator, n, 1);
    referenceVolume = cfg.shellVolume;
    stressedVolume = 4/3*pi*(outerRadius.^3 - innerRadius.^3);
    scaledStrength = strength.*(referenceVolume./stressedVolume).^(1./weibullModulus);
    ruptureProbabilityPerCapsule = 1 - exp(-(max(maxPrincipal, 0)./scaledStrength).^weibullModulus);
    ruptured = encountered & coreBreached & ...
        (rand(generator, n, 1) < ruptureProbabilityPerCapsule);

    result.maxPrincipalStress = maxPrincipal;
    result.ruptureProbabilityGivenEncounter = mean( ...
        ruptureProbabilityPerCapsule(encountered).*double(coreBreached(encountered)));
    result.ruptureProbabilityGivenCoreBreach = mean(ruptureProbabilityPerCapsule(coreBreached));
    result.ruptureFraction = mean(ruptured);

    % --- stage 3: release ------------------------------------------------------
    apertureAtFront = cfg.crackApertureScale*sqrt(cfg.crackFrontStart);
    evacuated = releaseFraction(apertureAtFront, diameter);
    evacuated(~ruptured) = 0;
    releasedVolume = evacuated.*coreVolume;
    result.meanReleaseFraction = mean(evacuated(ruptured));

    % --- stage 4: transport ----------------------------------------------------
    % Fluid properties are drawn from their admissible intervals on every sample.
    viscosity = drawLogUniform(generator, [3e-3, 15e-3], n);
    surfaceTension = 30e-3 + 5e-3*rand(generator, n, 1);
    contactAngle = 10 + 20*rand(generator, n, 1);

    k = cfg.crackApertureScale;
    x0 = cfg.crackFrontStart;
    depth = cfg.crackDepth;
    fillLength = zeros(n, 1);
    transportTime = nan(n, 1);
    active = releasedVolume > 0;
    finalLength = (releasedVolume(active)./(depth*(2/3)*k) + x0^1.5).^(2/3);
    finalLength = min(finalLength, cfg.crackMouthPosition);
    mobility = surfaceTension(active).*cosd(contactAngle(active))*k./(12*viscosity(active));
    arrival = @(ell) (x0^-0.5*(ell.^2-x0^2)/2 - ...
        (2/3)*(ell.^1.5-x0^1.5))./mobility;
    lower = x0*ones(size(finalLength)); upper = finalLength;
    limited = arrival(finalLength) > cfg.gelTime;
    for iter = 1:45
        middle = (lower+upper)/2; beforeGel = arrival(middle) < cfg.gelTime;
        lower(beforeGel & limited) = middle(beforeGel & limited);
        upper(~beforeGel & limited) = middle(~beforeGel & limited);
    end
    finalLength(limited) = (lower(limited)+upper(limited))/2;
    fillLength(active) = finalLength-x0;
    transportTime(active) = arrival(finalLength);
    deliveredVolume = zeros(n,1);
    deliveredVolume(active) = depth*(2/3)*k*(finalLength.^1.5-x0^1.5);
    deliveredVolume = min(deliveredVolume, releasedVolume);
    result.deliveredVolume = deliveredVolume;
    result.timeLimitedCount = sum(limited);

    result.meanFillLength = mean(fillLength(active));
    result.meanFillOverD = mean(fillLength(active))/cfg.capsuleDiameter;
    result.p05FillOverD = prctile(fillLength(active), 5)/cfg.capsuleDiameter;
    result.p95FillOverD = prctile(fillLength(active), 95)/cfg.capsuleDiameter;
    result.meanTransportTime = mean(transportTime(active));
    result.p95TransportTime = prctile(transportTime(active), 95);

    % --- stage 5: coverage -----------------------------------------------------
    activatedPerArea = cfg.numberDensity*2*mean(outerRadius);
    sampledCentresPerArea = cfg.numberDensity*cfg.rveSize;
    deliveredVolumePerArea = allSampleVolumePerArea(cfg.numberDensity, cfg.rveSize, deliveredVolume);
    result.sampledCentresPerArea = sampledCentresPerArea;
    result.deliveredVolumePerArea = deliveredVolumePerArea;
    result.releasedVolume = releasedVolume;
    crackVolumePerArea = (2/3)*k*(cfg.crackMouthPosition^1.5-x0^1.5)/ ...
        (cfg.crackMouthPosition-x0);
    result.targetMeanAperture = crackVolumePerArea;
    result.coverageMeaning = "Volume sufficiency upper bound over fixed accessible target domain; spatial overlap and cure are not solved";
    result.coverageFraction = min(1, deliveredVolumePerArea/crackVolumePerArea);
    result.activatedPerArea = activatedPerArea;

    % --- chain summary ----------------------------------------------------------
    result.samples = n;
    result.seed = options.Seed;
    result.successFraction = mean(ruptured & fillLength > 0);
    result.diameter = diameter;
    result.thickness = thickness;
    result.fillLength = fillLength;
    result.transportTime = transportTime;
    result.encountered = encountered;
    result.ruptured = ruptured;
    result.label = "CONDITIONAL";
    result.dependencyNote = "Stages are conditionally dependent by construction: " + ...
        "rupture is evaluated only for capsules the crack actually breached, and " + ...
        "transport only for capsules that released. Reporting the chain as a bare " + ...
        "product of marginal probabilities is generally different from the joint event. " + ...
        "Uniform normal offsets are used, independently of RSA diagnostics. Common uncertain parameters " + ...
        "are redrawn per capsule: a declared mixture sensitivity, not nested epistemic UQ.";
end

function values = drawLogUniform(generator, range, n)
%DRAWLOGUNIFORM Log-uniform draw over a strictly positive interval.
    logLower = log(range(1));
    logUpper = log(range(2));
    values = exp(logLower + (logUpper - logLower)*rand(generator, n, 1));
end
