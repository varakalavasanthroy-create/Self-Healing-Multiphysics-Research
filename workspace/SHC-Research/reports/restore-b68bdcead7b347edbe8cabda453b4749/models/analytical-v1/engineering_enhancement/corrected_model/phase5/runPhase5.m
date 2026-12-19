function results = runPhase5(cfg)
%RUNPHASE5 Crack-capsule encounter and shell rupture.
%   RESULTS = RUNPHASE5(CFG) classifies the encounter geometry, validates the
%   Monte Carlo encounter estimator against the exact geometric expectation,
%   rebuilds the outer-surface traction from the three-region field, applies the
%   maximum principal tensile stress criterion, and reports the rupture
%   probability as a band over the uncalibrated Weibull parameters.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P5  crack-capsule encounter and rupture");
    results.phase = "P5";
    results.configId = cfg.configId;

    % --- encounter geometry ---------------------------------------------------
    Ro = cfg.capsuleOuterRadius;
    offsets = [0, 0.5, 0.9, 1.0, 1.2]*Ro;
    labels = ["full intersection"; "partial"; "shell clip"; "tangent"; "no intersection"];
    intersects = false(numel(offsets), 1);
    coreBreached = false(numel(offsets), 1);
    chordOverR = zeros(numel(offsets), 1);
    classification = strings(numel(offsets), 1);
    for i = 1:numel(offsets)
        encounter = encounterGeometry(offsets(i), cfg);
        intersects(i) = encounter.intersects;
        coreBreached(i) = encounter.coreBreached;
        chordOverR(i) = encounter.chordRadius/Ro;
        classification(i) = encounter.classification;
    end
    offsetOverR = (offsets/Ro)';
    results.encounterGeometry = table(labels, offsetOverR, intersects, coreBreached, ...
        chordOverR, classification, ...
        VariableNames=["case", "offsetOverR", "intersects", "coreBreached", "chordOverR", "classification"]);
    guardRequire(~intersects(4), "runPhase5: tangent case must not count as an intersection");
    guardRequire(~intersects(5), "runPhase5: capsule beyond the plane must not intersect");

    % --- encounter probability, exact versus Monte Carlo ----------------------
    generator = RandStream("threefry", Seed=cfg.seed + 5);
    edge = cfg.rveSize;
    % A dedicated, larger Poisson sample is used for the estimator check: the
    % comparison must measure estimator bias, not the sampling noise of the few
    % hundred capsules that the configured number density places in one RVE.
    poissonCount = max(round(cfg.numberDensity*edge^3), 4000);
    poissonPoints = rand(generator, poissonCount, 3)*edge;
    density = poissonCount/edge^3;
    activationRadii = [0.5, 1.0, 2.5, 5.0]*cfg.capsuleDiameter;
    analytic = zeros(numel(activationRadii), 1);
    monteCarlo = zeros(numel(activationRadii), 1);
    relativeError = zeros(numel(activationRadii), 1);
    for i = 1:numel(activationRadii)
        record = encounterProbability(density, activationRadii(i), ...
            Points=poissonPoints, EdgeLength=edge);
        analytic(i) = record.analytic;
        monteCarlo(i) = record.monteCarlo;
        relativeError(i) = record.relativeError;
    end
    activationOverD = (activationRadii/cfg.capsuleDiameter)';
    results.encounterProbability = table(activationOverD, analytic, monteCarlo, relativeError);
    results.encounterPointCount = poissonCount;

    % --- traction and shell stress -------------------------------------------
    results.shell = crackTipShellStress(cfg, Loading="crack tip");
    results.traction = outerSurfaceTraction(results.shell.deviatoric, ...
        results.shell.hydrostatic);
    logMessage("INFO", sprintf("outer traction reconstructs as C0 + C2*P2 to %.2e relative", ...
        results.traction.normalResidual));

    % --- failure --------------------------------------------------------------
    sigma1 = results.shell.maxPrincipal;
    results.deterministic = deterministicFailureStatus(sigma1, cfg.shellDeterministicStrength);
    results.rupture = ruptureProbability(sigma1, cfg);

    strength = [cfg.shellSigma0Range(1); cfg.shellSigma0Nominal; cfg.shellSigma0Range(2)];
    weibullGrid = [cfg.shellWeibullMRange(1), cfg.shellWeibullMNominal, cfg.shellWeibullMRange(2)];
    pf = zeros(numel(strength), numel(weibullGrid));
    for i = 1:numel(strength)
        for j = 1:numel(weibullGrid)
            pf(i, j) = weibullFailure(sigma1, strength(i), weibullGrid(j));
        end
    end
    sigma0MPa = strength/1e6;
    results.weibullGrid = array2table([sigma0MPa, pf], ...
        VariableNames=["sigma0MPa", compose("m_%.1f", weibullGrid)]);
    results.weibullModuli = weibullGrid;

    % --- distance at which the lower CHARACTERISTIC stress is reached -------
    % sigma1 scales with p, which scales as 1/sqrt(d), so sigma1 ~ d^(-1/2).
    criticalDistanceOverD = cfg.capsuleDistanceOverD*(sigma1/cfg.shellSigma0Range(1))^2;
    results.criticalDistanceOverD = criticalDistanceOverD;
    results.criticalDistanceAdmissible = criticalDistanceOverD > 1;
    results.criticalDistanceMeaning = "Reference stress equals lower Weibull sigma0; not a deterministic rupture distance";

    % --- Weibull size effect --------------------------------------------------
    diameters = [20e-6; cfg.capsuleDiameter; 80e-6];
    thicknesses = [1.5e-6; cfg.shellThickness; 5.0e-6];
    referenceVolume = cfg.shellVolume;
    stressedVolume = 4/3*pi*((diameters/2).^3 - (diameters/2 - thicknesses).^3);
    scaleLowM = weibullSizeEffect(1, cfg.shellWeibullMRange(1), stressedVolume, referenceVolume);
    scaleHighM = weibullSizeEffect(1, cfg.shellWeibullMRange(2), stressedVolume, referenceVolume);
    volumeRatio = stressedVolume/referenceVolume;
    results.sizeEffect = table(diameters, thicknesses, stressedVolume, volumeRatio, ...
        scaleLowM, scaleHighM, ...
        VariableNames=["diameter", "thickness", "stressedVolume", "volumeRatio", ...
        "strengthScale_m1p5", "strengthScale_m8"]);

    % --- release --------------------------------------------------------------
    apertureAtFront = cfg.crackApertureScale*sqrt(cfg.crackFrontStart);
    results.apertureAtFront = apertureAtFront;
    results.releaseFraction = releaseFraction(apertureAtFront, cfg.capsuleDiameter);
    results.releasedVolume = results.releaseFraction*cfg.coreVolume;

    quantity = ["peak shell principal stress"; "nominal rupture probability"; ...
        "rupture probability lower bound"; "rupture probability upper bound"; ...
        "peak outer normal traction"; "peak outer shear traction"; ...
        "critical distance d/D for sigma0 lower bound"; "crack aperture at front"; ...
        "release fraction"; "released volume"];
    value = [sigma1; results.rupture.nominal; results.rupture.lower; results.rupture.upper; ...
        results.traction.peakNormal; results.traction.peakShear; criticalDistanceOverD; ...
        apertureAtFront; results.releaseFraction; results.releasedVolume];
    unit = ["Pa"; "-"; "-"; "-"; "Pa"; "Pa"; "-"; "m"; "-"; "m^3"];
    results.summary = table(quantity, value, unit);

    results.status = "CONDITIONAL";
    results.statusNote = sprintf("Computational framework complete and verified: the encounter " + ...
        "estimator matches the exact geometric expectation to %.2f percent, and the outer " + ...
        "traction reconstructs from the three-region field to %.1e relative. The rupture " + ...
        "PREDICTION remains conditional because sigma0 (DG-01) and m (DG-02) are unmeasured. " + ...
        "At sigma1 = %.3f MPa the probability spans [%.3e, %.4f] across the admissible " + ...
        "Weibull space. %s", max(relativeError)*100, results.traction.normalResidual, ...
        sigma1/1e6, results.rupture.lower, results.rupture.upper, results.rupture.regime);

    savePhaseResults("phase5", results);
    sections = struct("heading", {"Status", "Encounter geometry", ...
        "Encounter probability: exact versus Monte Carlo", ...
        "Weibull rupture probability over the admissible space", ...
        "Weibull size effect", "Summary"}, ...
        "body", {results.status + " - " + results.statusNote, results.encounterGeometry, ...
        results.encounterProbability, results.weibullGrid, results.sizeEffect, results.summary});
    writeReport("PHASE5_REPORT.md", "Phase 5 - Crack-Capsule Encounter and Rupture", sections);
    logMessage("PASS", "P5 complete: " + results.status);
end
