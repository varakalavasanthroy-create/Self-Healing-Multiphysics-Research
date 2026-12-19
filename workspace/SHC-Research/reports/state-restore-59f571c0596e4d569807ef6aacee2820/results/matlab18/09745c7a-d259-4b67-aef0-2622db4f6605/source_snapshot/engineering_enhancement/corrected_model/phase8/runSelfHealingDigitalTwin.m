function twin = runSelfHealingDigitalTwin(cfg, options)
%RUNSELFHEALINGDIGITALTWIN Complete input-to-output digital twin pipeline.
%   TWIN = RUNSELFHEALINGDIGITALTWIN(CFG) executes the full physical chain in
%   one call and returns a structured result carrying every stage output with
%   its traceability record:
%
%     input -> material -> geometry -> crack field -> capsule encounter ->
%     three-region elasticity -> shell stress -> rupture -> release ->
%     transport -> healing -> multicapsule -> uncertainty -> output
%
%   Each stage calls the same verified module the corresponding phase uses, so
%   the twin and the phase reports cannot drift apart.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.RunPopulation (1,1) logical = true
        options.Samples (1,1) double = cfg.mcN
        options.ReleaseMode (1,1) string = "physical"
        options.Ruptured (1,1) logical = false
    end
    twin.configId = cfg.configId;
    twin.timestamp = string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));
    twin.stageOrder = ["input", "material", "geometry", "crackField", "encounter", ...
        "threeRegion", "shellStress", "rupture", "release", "transport", "healing", ...
        "multicapsule", "uncertainty", "output"];

    % --- input and material ----------------------------------------------------
    twin.input = cfg.toStruct();
    twin.material.epoxy = getMaterialProperties("epoxy", cfg);
    twin.material.pmma = getMaterialProperties("pmma", cfg);
    twin.material.core = getMaterialProperties("core", cfg);
    [twin.material.dcpdState, twin.material.dcpdCanFlow] = dcpdPhysicalState(cfg.temperature, Grade=cfg.fluidGrade, PhaseState=cfg.fluidPhaseState);
    guardRequire(twin.material.dcpdCanFlow, ...
        "runSelfHealingDigitalTwin: fluid phase does not permit flow; supply grade-specific evidence or an explicit assumed-liquid sensitivity state");

    % --- geometry ---------------------------------------------------------------
    twin.geometry.capsule = capsuleGeometry(cfg.capsuleDiameter, cfg.shellThickness);
    twin.geometry.crack = crackGeometry(cfg);

    % --- crack field ------------------------------------------------------------
    twin.crackField.state = crackTipStressState(cfg);
    twin.crackField.validity = finiteFieldValidity(cfg);

    % --- encounter ---------------------------------------------------------------
    twin.encounter.geometry = encounterGeometry(0, cfg);
    twin.encounter.probability = encounterProbability(cfg.numberDensity, ...
        cfg.capsuleOuterRadius);

    % --- three-region elasticity and shell stress ---------------------------------
    shell = crackTipShellStress(cfg);
    twin.threeRegion.deviatoric = shell.deviatoric;
    twin.threeRegion.hydrostatic = shell.hydrostatic;
    twin.threeRegion.traction = outerSurfaceTraction(shell.deviatoric, shell.hydrostatic);
    twin.shellStress.result = shell;
    twin.shellStress.maxPrincipal = makeResult(shell.maxPrincipal, "Pa", ...
        Source="exact three-region solution", ...
        Equation="sigma_1 = max eigenvalue of the shell stress tensor", ...
        Function="threeRegionShellField", Phase="P4", ConfigId=cfg.configId, ...
        Validation="NUMERICALLY VERIFIED");

    % --- rupture ------------------------------------------------------------------
    twin.rupture.deterministic = deterministicFailureStatus(shell.maxPrincipal, cfg.shellDeterministicStrength);
    twin.rupture.band = ruptureProbability(shell.maxPrincipal, cfg);
    twin.rupture.probability = makeResult(twin.rupture.band.nominal, "-", ...
        Source="DG-01 and DG-02 are unmeasured", ...
        Equation="P_f = 1 - exp(-(sigma/sigma0)^m)", Function="ruptureProbability", ...
        Phase="P5", ConfigId=cfg.configId, Validation="CONDITIONAL");

    % --- release and transport -------------------------------------------------------
    apertureAtFront = twin.geometry.crack.w0;
    twin.release.fraction = releaseFraction(apertureAtFront, cfg.capsuleDiameter);
    guardRequire(any(options.ReleaseMode == ["physical", "decoupled_benchmark"]), ...
        "runSelfHealingDigitalTwin: unknown release mode");
    twin.release.mode = options.ReleaseMode;
    ruptured = options.Ruptured || ...
        (twin.rupture.deterministic.evaluated && twin.rupture.deterministic.fails);
    if options.ReleaseMode == "decoupled_benchmark"
        ruptured = true;
        twin.release.status = "NUMERICAL_BENCHMARK: available liquid supplied independently of rupture";
    elseif ~twin.rupture.deterministic.evaluated && ~options.Ruptured
        twin.release.status = "NOT_CALIBRATED: no established rupture event; released liquid held at zero";
    else
        twin.release.status = "CONDITIONAL_PHYSICAL_CHAIN";
    end
    twin.release.ruptured = ruptured;
    twin.release.volume = double(ruptured)*twin.release.fraction*cfg.coreVolume;

    transport = TransportModel(cfg, CoreVolume=twin.release.volume);
    [time, position, ledger] = run(transport, Steps=cfg.transportSteps, ...
        GelTime=cfg.gelTime, EndLength=cfg.crackMouthPosition);
    twin.transport.model = transport;
    twin.transport.time = time;
    twin.transport.position = position;
    twin.transport.ledger = ledger;
    twin.transport.groups = dimensionlessGroups(transport, ledger, cfg);
    guardRequire(ledger.conserved, "runSelfHealingDigitalTwin: transport mass is not conserved");

    % --- healing -----------------------------------------------------------------------
    targetLength = cfg.crackMouthPosition-cfg.crackFrontStart;
    targetMeanAperture = (2/3)*cfg.crackApertureScale* ...
        (cfg.crackMouthPosition^1.5-cfg.crackFrontStart^1.5)/targetLength;
    twin.healing.coverage = healingCoverage(ledger.releasedVolume, targetLength, ...
        targetMeanAperture, cfg.crackDepth);

    % --- multicapsule and uncertainty ---------------------------------------------------
    if options.RunPopulation
        twin.multicapsule = monteCarloHealingChain(cfg, Samples=options.Samples);
        stageProbabilities = struct( ...
            "encounter", twin.multicapsule.encounterProbability, ...
            "ruptureGivenEncounter", twin.multicapsule.ruptureProbabilityGivenEncounter, ...
            "releaseGivenRupture", twin.release.fraction, ...
            "transportGivenRelease", 1.0, ...
            "healingGivenDelivery", twin.healing.coverage.fraction);
        twin.uncertainty.chain = successChain(stageProbabilities);
        twin.uncertainty.chain.label = "ILLUSTRATIVE_VOLUME_RATIO_PRODUCT";
    else
        twin.multicapsule = struct("skipped", true);
        twin.uncertainty.chain = struct("skipped", true);
    end

    % --- output ----------------------------------------------------------------------------
    quantity = ["crack-plane stress p"; "peak shell principal stress"; ...
        "nominal rupture probability"; "release fraction"; "released volume"; ...
        "fill length"; "fill length over D"; "transport time"; "coverage fraction"];
    value = [twin.crackField.state.p; shell.maxPrincipal; twin.rupture.band.nominal; ...
        twin.release.fraction; ledger.releasedVolume; ledger.fillLength; ...
        ledger.fillLength/cfg.capsuleDiameter; ledger.finalTime; twin.healing.coverage.fraction];
    unit = ["Pa"; "Pa"; "-"; "-"; "m^3"; "m"; "-"; "s"; "-"];
    twin.output = table(quantity, value, unit);
end
