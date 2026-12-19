function results = runPhase7(cfg)
%RUNPHASE7 Multicapsule population, spatial statistics and robustness.
%   RESULTS = RUNPHASE7(CFG) builds the correlated capsule population, verifies
%   that the requested marginals and correlation are recovered, compares Poisson
%   and hard-core spatial patterns, runs the Monte Carlo convergence ladder, and
%   executes the joint healing-chain Monte Carlo through the validated modules.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", sprintf("P7  multicapsule population and robustness (N = %g)", cfg.mcN));
    results.phase = "P7";
    results.configId = cfg.configId;

    population = CapsulePopulation(cfg);
    results.populationStatus = population.statusNote;
    generator = RandStream("threefry", Seed=cfg.seed + 7);
    results.statistics = statistics(population, cfg.mcN, generator);
    guardRequire(abs(results.statistics.diameterMean - cfg.capsuleDiameter)/cfg.capsuleDiameter < 0.01, ...
        "runPhase7: sampled diameter mean does not recover the requested mean");
    guardRequire(abs(results.statistics.diameterCv - cfg.diameterCv) < 0.01, ...
        "runPhase7: sampled diameter CV does not recover the requested CV");
    guardRequire(abs(results.statistics.sampleCorrelation - cfg.correlationDt) < 0.06, ...
        "runPhase7: sampled correlation does not recover the requested correlation");
    guardRequire(results.statistics.admissible, ...
        "runPhase7: a sample violates the geometric admissibility condition t < R");

    results.volumeFraction = volumeFraction(population, cfg.numberDensity, cfg.mcN, ...
        RandStream("threefry", Seed=cfg.seed + 8));

    % --- spatial statistics ---------------------------------------------------
    edge = cfg.rveSize;
    spatialGenerator = RandStream("threefry", Seed=cfg.seed + 9);
    poissonCount = 600;
    poissonPoints = rand(spatialGenerator, poissonCount, 3)*edge;
    [rPoisson, gPoisson] = pairCorrelation(poissonPoints, edge, RMax=120e-6, NBins=12);
    exclusion = 1.5*cfg.capsuleDiameter;
    [hardCorePoints, rsaReport] = rsaHardCore(400, edge, exclusion, Generator=spatialGenerator);
    [rHard, gHard] = pairCorrelation(hardCorePoints, edge, RMax=120e-6, NBins=12);

    results.poissonPoints = poissonPoints;
    results.hardCorePoints = hardCorePoints;
    results.rsaReport = rsaReport;
    results.pairCorrelationPoisson = table(rPoisson(:), gPoisson(:), ...
        VariableNames=["r", "g"]);
    results.pairCorrelationHardCore = table(rHard(:), gHard(:), ...
        VariableNames=["r", "g"]);
    results.meanPoissonG = mean(gPoisson(3:end));
    guardRequire(abs(results.meanPoissonG - 1) < 0.15, ...
        "runPhase7: Poisson pair correlation does not approach one - estimator is biased");
    insideExclusion = gHard(rHard < exclusion);
    guardRequire(all(insideExclusion < 1e-9), ...
        "runPhase7: hard-core pair correlation is non-zero inside the exclusion distance");

    nnPoisson = nearestNeighbour(poissonPoints, Periodic=true, EdgeLength=edge);
    nnHardCore = nearestNeighbour(hardCorePoints, Periodic=true, EdgeLength=edge);
    results.nearestNeighbourPoisson = nnPoisson;
    results.nearestNeighbourHardCore = nnHardCore;
    pattern = ["Poisson"; "hard core"];
    meanDistance = [mean(nnPoisson); mean(nnHardCore)];
    minDistance = [min(nnPoisson); min(nnHardCore)];
    pointCount = [poissonCount; size(hardCorePoints, 1)];
    results.spacing = table(pattern, pointCount, meanDistance, minDistance);
    guardRequire(mean(nnHardCore) > mean(nnPoisson), ...
        "runPhase7: clustering control did not change the spacing statistics");
    guardRequire(min(nnHardCore) >= exclusion - 1e-12, ...
        "runPhase7: hard-core pattern violates its own minimum spacing");

    radii = linspace(exclusion/2, 120e-6, 12);
    results.ripleyK = table(radii(:), ripleyK(hardCorePoints, edge, radii)', ...
        (4/3*pi*radii(:).^3), VariableNames=["r", "K", "KPoisson"]);

    % --- convergence and sensitivity ------------------------------------------
    results.convergence = monteCarloConvergence(population, cfg.mcLevels);
    results.distributionShape = distributionShapeSensitivity(cfg);
    results.correlation = correlationSensitivity(cfg);

    % --- joint chain -----------------------------------------------------------
    % Build and verify the exact scale-invariance reduction once, so the chain
    % calls the real three-region solution rather than a proxy, and the cost of
    % interpolating between tabulated t/R values is measured, not assumed.
    [~, stressModel] = shellStressCoefficient(0.1, cfg, ForceRebuild=true, Verify=true);
    results.shellStressModel = stressModel;
    logMessage("INFO", sprintf("shell stress reduction tabulated at %d points; interpolation error %.2e", ...
        stressModel.gridPoints, stressModel.maxInterpolationError));
    guardRequire(stressModel.maxInterpolationError < 1e-4, ...
        "runPhase7: the shell stress reduction does not reproduce the exact solver closely enough");
    results.chain = monteCarloHealingChain(cfg);

    quantity = ["sampled diameter mean"; "sampled diameter CV"; "sampled correlation"; ...
        "95 percent CI half-width on the mean"; "capsule volume fraction"; ...
        "Poisson mean g(r)"; "hard-core capsules placed"; "encounter probability"; ...
        "core breach probability"; "rupture probability given encounter"; ...
        "mean release fraction"; "mean fill length over D"; "healing coverage fraction"];
    value = [results.statistics.diameterMean; results.statistics.diameterCv; ...
        results.statistics.sampleCorrelation; results.statistics.meanCi95HalfWidth; ...
        results.volumeFraction; results.meanPoissonG; size(hardCorePoints, 1); ...
        results.chain.encounterProbability; results.chain.coreBreachProbability; ...
        results.chain.ruptureProbabilityGivenEncounter; results.chain.meanReleaseFraction; ...
        results.chain.meanFillOverD; results.chain.coverageFraction];
    unit = ["m"; "-"; "-"; "m"; "-"; "-"; "-"; "-"; "-"; "-"; "-"; "-"; "-"];
    results.summary = table(quantity, value, unit);

    results.status = "CONDITIONAL";
    results.statusNote = sprintf("Population and spatial statistics verified: marginals and " + ...
        "correlation recovered, Poisson g(r) = %.4f, hard-core exclusion respected, and the " + ...
        "joint chain drives every stage through its component model rather than a shared " + ...
        "proxy. Convergence is demonstrated to N = %g; a full N = 1e6 run remains available " + ...
        "as a local high-resolution reproducibility run. CONDITIONAL because the thickness " + ...
        "spread and the diameter-thickness correlation are user-supplied sensitivity inputs " + ...
        "(DG-15), and the distribution shape is a tier-E assumption whose 99.9th percentile " + ...
        "spans %.1f percent across admissible families.", results.meanPoissonG, ...
        max(cfg.mcLevels), results.distributionShape.Properties.UserData.p999Spread*100);

    savePhaseResults("phase7", results);
    sections = struct("heading", {"Status", "Population status", "Monte Carlo convergence", ...
        "Distribution shape sensitivity", "Correlation sensitivity", "Spatial statistics", "Summary"}, ...
        "body", {results.status + " - " + results.statusNote, results.populationStatus, ...
        results.convergence, results.distributionShape, results.correlation, ...
        results.spacing, results.summary});
    writeReport("PHASE7_REPORT.md", "Phase 7 - Multicapsule Population and Robustness", sections);
    logMessage("PASS", "P7 complete: " + results.status);
end
