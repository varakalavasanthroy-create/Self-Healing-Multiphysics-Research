function results = runAllTests(options)
%RUNALLTESTS Execute the complete verification suite.
%   RESULTS = RUNALLTESTS() runs every test and returns a table of outcomes.
%   Each test is a local function returning a struct with fields name, passed
%   and detail.
%
%   The suite covers units and guards, geometry, materials, the Williams field,
%   the Goodier cavity, the exact three-region solution, C2, the shell stress,
%   the Weibull criterion, the encounter estimator, transport, mass
%   conservation, the population and its spatial statistics, the Monte Carlo
%   chain, the frozen regression benchmarks and the legacy-physics scan.
    arguments
        options.Config (1,1) ProjectConfig = ProjectConfig()
        options.Quick (1,1) logical = false
    end
    cfg = options.Config;
    logMessage("PHASE", "Test suite");
    tests = {@testUnits, @testGuards, @testEvidenceTiers, @testGeometry, ...
        @testMaterials, @testWilliamsField, @testCrackPlaneDeviator, ...
        @testNavierModes, @testGoodierCavity, @testThreeRegionLimits, ...
        @testC2Benchmarks, @testShellStressBenchmarks, @testShellStressReduction, ...
        @testOuterTraction, @testWeibull, @testWeibullSizeEffect, @testEncounter, ...
        @testTransportClosedForm, @testMassConservation, @testTransportRegression, ...
        @testDimensionlessGroups, @testNonWetting, @testPopulation, ...
        @testSpatialStatistics, @testMonteCarloChain, @testOdeReference, ...
        @testGoGateLogic, @testLegacyPhysics, @testSimulinkTwin};

    name = strings(numel(tests), 1);
    passed = false(numel(tests), 1);
    detail = strings(numel(tests), 1);
    elapsed = zeros(numel(tests), 1);
    status = repmat("FAIL", numel(tests), 1);
    for i = 1:numel(tests)
        startTime = tic;
        try
            outcome = tests{i}(cfg, options.Quick);
            name(i) = outcome.name;
            passed(i) = outcome.passed;
            detail(i) = outcome.detail;
            if isfield(outcome, "status"), status(i) = outcome.status;
            elseif outcome.passed, status(i) = "PASS"; end
        catch err
            name(i) = string(func2str(tests{i}));
            passed(i) = false;
            detail(i) = "ERROR: " + string(err.message);
        end
        elapsed(i) = toc(startTime);
        if status(i) == "NOT_EXECUTED"
            logMessage("WARN", sprintf("%-32s SKIPPED: %s", name(i), detail(i)));
        elseif passed(i)
            logMessage("PASS", sprintf("%-32s %s", name(i), detail(i)));
        else
            logMessage("FAIL", sprintf("%-32s %s", name(i), detail(i)));
        end
    end
    results = table(name, passed, status, detail, elapsed);
    passCount = sum(passed);
    logMessage("INFO", sprintf("TEST SUITE: %d of %d passed", passCount, numel(tests)));
    if passCount < numel(tests)
        logMessage("FAIL", "Test suite did not pass - do not proceed to the phases");
    end
    savePhaseResults("tests", struct("results", results, "passCount", passCount, ...
        "total", numel(tests), "allPassed", passCount == numel(tests)));
end

% ---------------------------------------------------------------- unit system
function out = testUnits(cfg, ~)
    summary = validatePhysicalUnits(cfg);
    report = unitCheck("stress", "Pa", 1e6);
    out.name = "units";
    out.passed = all(summary.plausible) && report.plausible;
    out.detail = sprintf("%d parameters audited against the SI dictionary", height(summary));
end

function out = testGuards(cfg, ~)
    checks = false(6, 1);
    checks(1) = throwsGuard(@() checkPoisson(0.5));
    checks(2) = throwsGuard(@() checkPoisson(-1.5));
    checks(3) = throwsGuard(@() checkGeometry(cfg.capsuleOuterRadius, cfg.capsuleOuterRadius));
    checks(4) = throwsGuard(@() checkVolumeFraction(-0.1));
    checks(5) = throwsGuard(@() checkProbability(1.3));
    checks(6) = crackAperture(-5e-6) == 0 && crackAperture(3e-6) == 3e-6;
    out.name = "guards";
    out.passed = all(checks);
    out.detail = "invalid inputs rejected loudly; closed aperture gives exactly zero flow";
end

function out = testEvidenceTiers(~, ~)
    refused = ["F (was A)", "CONFLICTING", "DATA GAP - EV-B07", "AA", "ABC", ""];
    allRefused = true;
    for label = refused
        allRefused = allRefused && throwsAny(@() parseEvidenceTier(label));
    end
    correct = parseEvidenceTier("Tier 6") == "F" && parseEvidenceTier("tier a") == "A" && ...
        weakestTier(["A", "Tier B", "F"]) == "F" && isTierUsable("C") && ~isTierUsable("D");
    evidence = parameterEvidenceTable();
    report = validateEvidenceTable(evidence);
    out.name = "evidence tiers";
    out.passed = allRefused && correct && report.pass;
    out.detail = sprintf("%d ambiguous labels refused; %d tier-F parameters all carry NaN", ...
        numel(refused), report.tierFCount);
end

% ------------------------------------------------------------------- geometry
function out = testGeometry(cfg, ~)
    capsule = capsuleGeometry(cfg.capsuleDiameter, cfg.shellThickness);
    volumeIdentity = abs(capsule.coreVolume + capsule.shellVolume - capsule.totalVolume)/ ...
        capsule.totalVolume;
    tangent = intersectionGeometry(capsule.outerRadius, capsule.outerRadius);
    centred = intersectionGeometry(capsule.outerRadius, 0);
    beyond = intersectionGeometry(capsule.outerRadius, 1.2*capsule.outerRadius);
    out.name = "geometry";
    out.passed = volumeIdentity < 1e-14 && ~tangent.intersects && centred.intersects && ...
        ~beyond.intersects && abs(centred.chordRadius - capsule.outerRadius) < 1e-18;
    out.detail = sprintf("volume identity residual %.2e; tangent case excluded", volumeIdentity);
end

function out = testMaterials(cfg, ~)
    epoxy = validateMaterial(getMaterialProperties("epoxy", cfg));
    pmma = validateMaterial(getMaterialProperties("pmma", cfg));
    core = validateMaterial(getMaterialProperties("core", cfg));
    refusesExtrapolation = throwsGuard(@() getMaterialProperties("epoxy", cfg, Temperature=350));
    status = fluidPropertyStatus();
    unknownsHaveNoValue = all(isnan(status.value(status.recordStatus == "UNKNOWN")));
    [~, solidCannotFlow] = dcpdPhysicalState(280);
    out.name = "materials";
    out.passed = epoxy.pass && pmma.pass && core.pass && refusesExtrapolation && ...
        unknownsHaveNoValue && ~solidCannotFlow;
    out.detail = sprintf("elastic identities to %.1e; E(T) extrapolation refused; unknown grade phase does not establish liquid flow", ...
        max(epoxy.residualE, pmma.residualE));
end

% ------------------------------------------------------------- crack mechanics
function out = testWilliamsField(cfg, ~)
    nu = cfg.matrixNu;
    field = williamsCrackField(cfg.stressIntensity, cfg.crackTipDistance, 0, nu);
    p = cfg.stressIntensity/sqrt(2*pi*cfg.crackTipDistance);
    onPlane = abs(field.sigmaXX - p)/p < 1e-14 && abs(field.sigmaYY - p)/p < 1e-14 && ...
        abs(field.sigmaXY) < 1e-12*p;
    faces = williamsCrackField(cfg.stressIntensity, cfg.crackTipDistance, pi, nu);
    tractionFree = abs(faces.sigmaYY)/p < 1e-12 && abs(faces.sigmaXY)/p < 1e-12;
    planeStress = williamsCrackField(cfg.stressIntensity, cfg.crackTipDistance, 0, nu, ...
        Condition="plane stress");
    out.name = "Williams field";
    out.passed = onPlane && tractionFree && planeStress.sigmaZZ == 0;
    out.detail = "crack plane recovers sigma_xx = sigma_yy = p; crack faces traction free";
end

function out = testCrackPlaneDeviator(cfg, ~)
    nu = cfg.matrixNu;
    state = crackTipStressState(cfg);
    p = state.p;
    expectedMean = (2 + 2*nu)/3;
    expectedSZZ = (4*nu - 2)/3;
    meanOk = abs(state.sigmaM/p - expectedMean) < 1e-14;
    szzOk = abs(state.SZZ/p - expectedSZZ) < 1e-14;
    obsoleteRejected = abs(state.SZZ/p - (-0.100)) > 1e-3;
    out.name = "crack-plane deviator";
    out.passed = meanOk && szzOk && obsoleteRejected;
    out.detail = sprintf("sigmaM = %.3f*p, SZZ = %+.3f*p; obsolete -0.100*p absent", ...
        state.sigmaM/p, state.SZZ/p);
end

% ------------------------------------------------------------ three-region core
function out = testNavierModes(~, ~)
    report = verifyNavierResidual();
    out.name = "Navier modes";
    out.passed = report.pass;
    out.detail = sprintf("all four n = 2 modes satisfy Navier identically (numeric max %.1e)", ...
        report.maxNumericResidual);
end

function out = testGoodierCavity(cfg, ~)
    state = crackTipStressState(cfg);
    cavity = solveGoodierCavity(state.deviatoricAmplitude, state.sigmaM, cfg);
    out.name = "Goodier cavity";
    out.passed = cavity.maxResidual < 1e-12;
    out.detail = sprintf("cavity surface traction free to %.2e", cavity.maxResidual);
end

function out = testThreeRegionLimits(cfg, ~)
    limits = verifyThreeRegionLimits(cfg);
    out.name = "three-region limits";
    out.passed = limits.allPass;
    out.detail = sprintf("cavity %.1e, homogeneous %.1e, liquid %.1e, continuity %.1e, Legendre %.1e", ...
        limits.cavityC2Error, limits.homogeneousC2Error, limits.liquidLimitError, ...
        limits.continuityResidual, limits.legendreResidual);
end

function out = testC2Benchmarks(cfg, ~)
    benchmarks = regressionBenchmarks();
    tip = crackTipStressState(cfg);
    remote = crackTipStressState(cfg, Loading="remote");
    c2Tip = solveThreeRegionDeviatoric(tip.deviatoricAmplitude, cfg).C2/1e6;
    c2Remote = solveThreeRegionDeviatoric(remote.deviatoricAmplitude, cfg).C2/1e6;
    errorTip = abs(c2Tip - benchmarks.c2CrackTipMPa)/abs(benchmarks.c2CrackTipMPa);
    errorRemote = abs(c2Remote - benchmarks.c2RemoteMPa)/abs(benchmarks.c2RemoteMPa);
    out.name = "C2 benchmarks";
    out.passed = errorTip < benchmarks.relativeTolerance && errorRemote < benchmarks.relativeTolerance;
    out.detail = sprintf("C2 tip %.4f MPa, remote %.4f MPa", c2Tip, c2Remote);
end

function out = testShellStressBenchmarks(cfg, ~)
    benchmarks = regressionBenchmarks();
    tip = crackTipShellStress(cfg);
    remote = crackTipShellStress(cfg, Loading="remote");
    errorTip = abs(tip.maxPrincipal/1e6 - benchmarks.sigma1CrackTipMPa)/benchmarks.sigma1CrackTipMPa;
    errorRemote = abs(remote.maxPrincipal/1e6 - benchmarks.sigma1RemoteMPa)/benchmarks.sigma1RemoteMPa;
    out.name = "shell stress benchmarks";
    out.passed = errorTip < benchmarks.relativeTolerance && errorRemote < benchmarks.relativeTolerance;
    out.detail = sprintf("%.4f MPa crack tip, %.4f MPa remote", tip.maxPrincipal/1e6, ...
        remote.maxPrincipal/1e6);
end

function out = testShellStressReduction(cfg, ~)
    [~, model] = shellStressCoefficient(0.1, cfg, ForceRebuild=true, Verify=true);
    exactResult = crackTipShellStress(cfg, NTheta=181, NRadial=21);
    state = crackTipStressState(cfg);
    predicted = shellStressCoefficient(cfg.shellThickness/cfg.capsuleOuterRadius, cfg)*state.p;
    reductionError = abs(predicted - exactResult.maxPrincipal)/exactResult.maxPrincipal;
    out.name = "shell stress reduction";
    out.passed = model.maxInterpolationError < 1e-4 && reductionError < 1e-3;
    out.detail = sprintf("interpolation %.2e, reduction against exact solver %.2e", ...
        model.maxInterpolationError, reductionError);
end

function out = testOuterTraction(cfg, ~)
    shell = crackTipShellStress(cfg);
    traction = outerSurfaceTraction(shell.deviatoric, shell.hydrostatic);
    out.name = "outer traction";
    out.passed = traction.normalResidual < 1e-10 && traction.shearResidual < 1e-9;
    out.detail = sprintf("reconstructs as C0 + C2*P2 to %.2e", traction.normalResidual);
end

% ------------------------------------------------------------------- rupture
function out = testWeibull(cfg, ~)
    zeroStress = weibullFailure(0, 100e6, 4);
    compressive = weibullFailure(-50e6, 100e6, 4);
    atCharacteristic = weibullFailure(100e6, 100e6, 4);
    band = ruptureProbability(16.8009e6, cfg);
    verdict = principalStressFailure(16.8009e6, 120e6);
    out.name = "Weibull rupture";
    out.passed = zeroStress == 0 && compressive == 0 && ...
        abs(atCharacteristic - (1 - exp(-1))) < 1e-12 && band.upper > band.lower && ...
        ~verdict.fails && verdict.criterion == "maximum principal tensile stress";
    out.detail = sprintf("band [%.2e, %.4f]; compression carries no failure probability", ...
        band.lower, band.upper);
end

function out = testWeibullSizeEffect(~, ~)
    reference = 120e6;
    larger = weibullSizeEffect(reference, 1.5, 8, 1);
    smaller = weibullSizeEffect(reference, 1.5, 0.125, 1);
    highModulus = weibullSizeEffect(reference, 8, 8, 1);
    unity = weibullSizeEffect(reference, 4, 1, 1);
    out.name = "Weibull size effect";
    out.passed = larger < reference && smaller > reference && ...
        highModulus > larger && abs(unity - reference) < 1e-9;
    out.detail = sprintf("larger volume weaker (%.1f MPa), effect milder at high m (%.1f MPa)", ...
        larger/1e6, highModulus/1e6);
end

function out = testEncounter(cfg, ~)
    generator = RandStream("threefry", Seed=5);
    edge = cfg.rveSize;
    points = rand(generator, 8000, 3)*edge;
    density = 8000/edge^3;
    record = encounterProbability(density, 2.5*cfg.capsuleDiameter, ...
        Points=points, EdgeLength=edge);
    out.name = "encounter estimator";
    out.passed = record.relativeError < 0.08;
    out.detail = sprintf("Monte Carlo within %.2f percent of the exact geometric expectation", ...
        record.relativeError*100);
end

% ------------------------------------------------------------------ transport
function out = testTransportClosedForm(cfg, ~)
    transport = TransportModel(cfg, CoreVolume=cfg.coreVolume*1e9);
    convergence = transportGridConvergence(transport);
    errors = convergence.relativeError;
    out.name = "transport closed form";
    out.passed = all(diff(errors) < 0) && errors(end) < 1e-8;
    out.detail = sprintf("monotone convergence to %.2e against the closed form", errors(end));
end

function out = testMassConservation(cfg, ~)
    transport = TransportModel(cfg);
    [~, ~, ledger] = run(transport, Steps=4000);
    bounded = ledger.releasedVolume <= transport.coreVolume*(1 + 1e-12);
    large = TransportModel(cfg, CoreVolume=cfg.coreVolume*1e9);
    [~, ~, unbounded] = run(large, EndTime=1.0, Steps=4000);
    out.name = "mass conservation";
    out.passed = ledger.conserved && ledger.nonNegative && bounded && ...
        ledger.stopReason == "RESERVOIR_EXHAUSTED" && ...
        unbounded.stopReason ~= "RESERVOIR_EXHAUSTED";
    out.detail = sprintf("residual %.2e; reservoir cutoff fires; large reservoir becomes time-limited", ...
        abs(ledger.residual));
end

function out = testTransportRegression(cfg, ~)
    benchmarks = regressionBenchmarks();
    transport = TransportModel(cfg);
    [~, ~, ledger] = run(transport, Steps=cfg.transportSteps);
    fillError = abs(ledger.fillLength*1e6 - benchmarks.fillLengthMicron)/benchmarks.fillLengthMicron;
    fraction = releaseFraction(cfg.crackApertureScale*sqrt(cfg.crackFrontStart), cfg.capsuleDiameter);
    partial = TransportModel(cfg, CoreVolume=cfg.coreVolume*fraction);
    [~, ~, partialLedger] = run(partial, Steps=cfg.transportSteps);
    partialError = abs(partialLedger.fillLength/cfg.capsuleDiameter - ...
        benchmarks.partialReleaseFillOverD)/benchmarks.partialReleaseFillOverD;
    out.name = "transport regression";
    out.passed = fillError < benchmarks.relativeTolerance && ...
        partialError < benchmarks.relativeTolerance;
    out.detail = sprintf("fill %.4f um, partial %.4f D", ledger.fillLength*1e6, ...
        partialLedger.fillLength/cfg.capsuleDiameter);
end

function out = testDimensionlessGroups(cfg, ~)
    benchmarks = regressionBenchmarks();
    transport = TransportModel(cfg);
    [~, ~, ledger] = run(transport, Steps=cfg.transportSteps);
    groups = dimensionlessGroups(transport, ledger, cfg);
    errors = [abs(groups.reynolds - benchmarks.reynolds)/benchmarks.reynolds, ...
        abs(groups.bond - benchmarks.bond)/benchmarks.bond, ...
        abs(groups.capillary - benchmarks.capillary)/benchmarks.capillary, ...
        abs(groups.damkohler - benchmarks.damkohler)/benchmarks.damkohler];
    out.name = "dimensionless groups";
    out.passed = all(errors < benchmarks.groupTolerance) && groups.stokesValid && ...
        groups.gravityNegligible && ~groups.gelationLimited;
    out.detail = sprintf("Re %.3e, Bo %.3e, Ca %.3e, Da %.3e; not gelation-limited", ...
        groups.reynolds, groups.bond, groups.capillary, groups.damkohler);
end

function out = testNonWetting(cfg, ~)
    transport = TransportModel(cfg, ContactAngleDeg=120);
    [~, ~, ledger] = run(transport);
    gate = youngLaplaceGate(2.6e-5, cfg, ContactAngleDeg=120);
    record = contactAngleMode("imbibition");
    out.name = "wetting gates";
    out.passed = ledger.fillLength == 0 && ledger.stopReason == "NON_WETTING" && ...
        gate.pressure <= 0 && record.status == "EXPERIMENT_REQUIRED";
    out.detail = "non-wetting fluid blocks flow; static angle refused for an advancing front";
end

% ----------------------------------------------------------------- population
function out = testPopulation(cfg, quick)
    n = 5e4;
    if quick
        n = 1e4;
    end
    population = CapsulePopulation(cfg);
    stats = statistics(population, n, RandStream("threefry", Seed=2));
    meanOk = abs(stats.diameterMean - cfg.capsuleDiameter)/cfg.capsuleDiameter < 0.01;
    cvOk = abs(stats.diameterCv - cfg.diameterCv) < 0.01;
    correlationOk = abs(stats.sampleCorrelation - cfg.correlationDt) < 0.06;
    phi = volumeFraction(population, cfg.numberDensity, n, RandStream("threefry", Seed=3));
    out.name = "population";
    out.passed = meanOk && cvOk && correlationOk && stats.admissible && phi > 0 && phi < 0.6;
    out.detail = sprintf("mean %.3f um, CV %.4f, correlation %.4f, phi %.4f", ...
        stats.diameterMean*1e6, stats.diameterCv, stats.sampleCorrelation, phi);
end

function out = testSpatialStatistics(cfg, ~)
    edge = cfg.rveSize;
    generator = RandStream("threefry", Seed=7);
    poisson = rand(generator, 600, 3)*edge;
    [~, gPoisson] = pairCorrelation(poisson, edge, RMax=120e-6, NBins=12);
    exclusion = 1.5*cfg.capsuleDiameter;
    hardCore = rsaHardCore(400, edge, exclusion, Generator=generator);
    [rHard, gHard] = pairCorrelation(hardCore, edge, RMax=120e-6, NBins=12);
    nnPoisson = nearestNeighbour(poisson, Periodic=true, EdgeLength=edge);
    nnHard = nearestNeighbour(hardCore, Periodic=true, EdgeLength=edge);
    out.name = "spatial statistics";
    out.passed = abs(mean(gPoisson(3:end)) - 1) < 0.15 && ...
        all(gHard(rHard < exclusion) < 1e-9) && mean(nnHard) > mean(nnPoisson) && ...
        min(nnHard) >= exclusion - 1e-12;
    out.detail = sprintf("Poisson g(r) = %.4f; hard core empty inside exclusion; spacing increased", ...
        mean(gPoisson(3:end)));
end

function out = testMonteCarloChain(cfg, quick)
    samples = 2e4;
    if quick
        samples = 5e3;
    end
    chain = monteCarloHealingChain(cfg, Samples=samples);
    analyticEncounter = 2*cfg.capsuleOuterRadius/cfg.rveSize;
    encounterError = abs(chain.encounterProbability - analyticEncounter)/analyticEncounter;
    stagesDistinct = chain.encounterProbability ~= chain.ruptureProbabilityGivenEncounter && ...
        chain.ruptureProbabilityGivenEncounter ~= chain.meanReleaseFraction;
    out.name = "Monte Carlo chain";
    out.passed = encounterError < 0.1 && stagesDistinct && ...
        chain.coverageFraction >= 0 && chain.coverageFraction <= 1;
    out.detail = sprintf("encounter within %.2f percent of geometry; three stages computed distinctly", ...
        encounterError*100);
end

function out = testOdeReference(cfg, ~)
    reference = matlabOdeReferenceModel(cfg);
    out.name = "MATLAB ODE reference";
    out.passed = reference.closedFormError < 1e-4 && reference.fillLengthError < 1e-6 && ...
        reference.label == "MATLAB ODE REFERENCE" && reference.notSimulink;
    out.detail = sprintf("agrees with the closed form to %.2e; labelled MATLAB ODE REFERENCE, not Simulink", ...
        reference.closedFormError);
end

function out = testGoGateLogic(~, ~)
    green = goGate("test", struct("quantity", "x", "reference", 1, "observed", 1.001, ...
        "tolerance", 0.01, "category", "VERIFICATION"));
    red = goGate("test", struct("quantity", "x", "reference", 1, "observed", 2, ...
        "tolerance", 0.01, "category", "VERIFICATION"));
    zeroReference = goGate("test", struct("quantity", "x", "reference", 0, ...
        "observed", 1e-15, "tolerance", 1e-12, "category", "VERIFICATION"));
    notExecuted = goGate("test", struct("quantity", "x", "reference", NaN, ...
        "observed", NaN, "tolerance", NaN, "category", "VALIDATION"));
    out.name = "GO gate logic";
    out.passed = green.status == "GREEN" && red.status == "RED" && ...
        zeroReference.status == "GREEN" && notExecuted.status == "NOT EXECUTED";
    out.detail = "green, red, zero-reference and not-executed cases all classify correctly";
end

function out = testLegacyPhysics(~, ~)
    report = legacyPhysicsScanner();
    out.name = "legacy physics scan";
    out.passed = report.pass;
    out.detail = report.verdict;
end

function out = testSimulinkTwin(cfg, ~)
    % Exercise an arbitrary low threshold in the explicitly decoupled numerical benchmark.
    testCfg = cfg;
    testCfg.shellSigma0Nominal = 10e6; % explicit arbitrary threshold used only by the decoupled numerical benchmark
    comparison = compareMatlabSimulink(testCfg);
    out.name = "Simulink twin";
    if comparison.status == "NOT_EXECUTED"
        out.passed = false;
        out.status = "NOT_EXECUTED";
        out.detail = "Simulink comparison not executed; required verification remains incomplete";
    else
        out.passed = comparison.gate == "GREEN";
        out.detail = sprintf("RMSE %.2e, max error %.2e, gate %s", ...
            comparison.rmse, comparison.maxError, comparison.gate);
    end
end

% ------------------------------------------------------------------- helpers
function thrown = throwsGuard(fn)
%THROWSGUARD True when the function throws the project guard error.
    thrown = false;
    try
        fn();
    catch err
        thrown = strcmp(err.identifier, "SHM:guardFailed");
    end
end

function thrown = throwsAny(fn)
%THROWSANY True when the function throws any error.
    thrown = false;
    try
        fn();
    catch
        thrown = true;
    end
end
