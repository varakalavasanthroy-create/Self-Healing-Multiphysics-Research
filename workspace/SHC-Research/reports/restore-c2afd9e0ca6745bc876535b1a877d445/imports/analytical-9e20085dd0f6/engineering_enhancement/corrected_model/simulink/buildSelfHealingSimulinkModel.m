function report = buildSelfHealingSimulinkModel(cfg, options)
%BUILDSELFHEALINGSIMULINKMODEL Build the dynamic Simulink digital twin.
%   REPORT = BUILDSELFHEALINGSIMULINKMODEL(CFG) constructs the block diagram
%   programmatically and saves it under simulink/.
%
%   CHAIN
%     CrackField -> CapsuleEncounter -> CrackPlaneStressTransfer ->
%     ThreeRegionShellMechanics -> Rupture -> Release -> FiniteReservoir ->
%     TaperedCrackTransport -> Healing -> MulticapsulePopulation ->
%     HealingCoverage
%
%   WHAT THE MODEL ACTUALLY INTEGRATES
%     The mechanics are quasi-static: the applied stress intensity ramps, and
%     the shell stress follows it instantaneously through the exact
%     scale-invariance reduction sigma_1 = coefficient(t/R)*p. The coefficient
%     is computed once by the project's own three-region solver and enters the
%     model as a gain, so the Simulink model carries the same exact elasticity
%     as the MATLAB path rather than a reimplementation of it.
%
%     The genuinely dynamic part is the transport. Once rupture latches, the
%     front position L is integrated from
%         dL/dt = A/(L*(x0^-1/2 - L^-1/2)),  A = gamma*cos(theta)*k/(12*mu)
%     which is the distributed-resistance lubrication law, and the reservoir
%     depletes as V(L) = (2/3)*k*(L^3/2 - x0^3/2)*depth until it is spent.
%     That is a real initial-value problem with a stiff start, which is why the
%     model uses a stiff variable-step solver.
%
%   PARAMETERS
%     Numeric values are substituted into the block code from CFG at build time,
%     so the model is self-contained and reproducible, and rebuilding from a
%     different configuration produces a correspondingly different model. The
%     builder is the single source of truth; the .slx is a generated artefact.
%
%   AVAILABILITY
%     Requires Simulink. Without it this returns STATUS "NOT_EXECUTED" and
%     builds nothing. It never falls back to another model and never reports a
%     result it did not produce.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.OutputDir (1,1) string = fullfile(projectRoot(), "simulink")
        options.Open (1,1) logical = false
        options.StopTime (1,1) double = NaN
        options.ReleaseMode (1,1) string = "physical"
    end
    spec = simulinkModelSpecification(cfg);
    report.specification = spec;
    report.modelName = spec.modelName;
    report.requestedAt = string(datetime("now", Format="uuuu-MM-dd HH:mm:ss"));

    dependencies = checkDependencies(Verbose=false);
    if ~dependencies.hasSimulink
        report.status = "NOT_EXECUTED";
        report.reason = "Simulink is not installed or not licensed in this MATLAB session.";
        report.modelFile = "NOT AVAILABLE";
        logMessage("WARN", "Simulink unavailable - architecture generated, build deferred");
        return
    end

    guardRequire(any(options.ReleaseMode == ["physical", "decoupled_benchmark"]), ...
        "buildSelfHealingSimulinkModel: invalid release mode");
    if options.ReleaseMode == "physical" && ~isfinite(cfg.shellDeterministicStrength)
        report.status = "NOT_EXECUTED";
        report.reason = "Physical rupture latch requires separately calibrated deterministic strength or an event-history model; sigma0 is not a threshold.";
        report.modelFile = "NOT AVAILABLE";
        return
    end
    parameters = modelParameters(cfg);
    parameters.releaseMode = options.ReleaseMode;
    if options.ReleaseMode == "decoupled_benchmark"
        parameters.strength = cfg.shellSigma0Nominal; % explicit arbitrary benchmark threshold
    end
    report.releaseMode = options.ReleaseMode;
    report.verificationStatus = "NOT_EXECUTED";
    report.populationMeaning = "Separate uniform core-breach band volume-sufficiency upper bound; no spatial-overlap solver";
    if isnan(options.StopTime)
        stopTime = parameters.rampTime + 6*parameters.transportTimeScale;
    else
        stopTime = options.StopTime;
    end
    report.parameters = parameters;

    modelName = char(spec.modelName);
    if bdIsLoaded(modelName)
        close_system(modelName, 0);
    end
    new_system(modelName);
    cleanup = onCleanup(@() closeIfLoaded(modelName));

    layout = struct("x", 40, "y", 60, "dx", 190, "dy", 95, "w", 130, "h", 60);
    buildBlocks(modelName, layout, parameters);
    connectChain(modelName);
    configureSolver(modelName, stopTime);

    if ~isfolder(options.OutputDir)
        mkdir(options.OutputDir);
    end
    modelFile = fullfile(options.OutputDir, modelName + ".slx");
    save_system(modelName, modelFile);

    report.status = "BUILT";
    report.reason = "Model constructed and saved.";
    report.modelFile = string(modelFile);
    report.stopTime = stopTime;
    report.blockCount = numel(find_system(modelName, LookUnderMasks="all", Type="Block"));
    if options.Open
        open_system(modelName);
        clear cleanup
    end
    logMessage("PASS", sprintf("Simulink model built: %d blocks -> %s", ...
        report.blockCount, report.modelFile));
end

function parameters = modelParameters(cfg)
%MODELPARAMETERS Numeric constants substituted into the generated block code.
    parameters.distance = cfg.crackTipDistance;
    parameters.stressIntensity = cfg.stressIntensity;
    parameters.rampTime = 1e-3;
    % The exact three-region result enters as a single coefficient, which is
    % legitimate because linear elasticity on a sphere is scale invariant and
    % the whole far field is proportional to p.
    parameters.stressCoefficient = shellStressCoefficient( ...
        cfg.shellThickness/cfg.capsuleOuterRadius, cfg);
    parameters.strength = cfg.shellDeterministicStrength;
    parameters.apertureScale = cfg.crackApertureScale;
    parameters.frontStart = cfg.crackFrontStart;
    parameters.depth = cfg.crackDepth;
    parameters.coreVolume = cfg.coreVolume;
    parameters.releaseFraction = releaseFraction( ...
        cfg.crackApertureScale*sqrt(cfg.crackFrontStart), cfg.capsuleDiameter);
    parameters.availableVolume = parameters.releaseFraction*parameters.coreVolume;
    parameters.mobility = cfg.fluidSurfaceTension*cosd(cfg.fluidContactAngleDeg)* ...
        cfg.crackApertureScale/(12*cfg.fluidViscosity);
    transport = TransportModel(cfg, CoreVolume=parameters.availableVolume);
    parameters.finalLength = lengthOfVolume(transport, transport.availableVolume);
    parameters.transportTimeScale = exactTime(transport, parameters.finalLength);
    parameters.apertureAtFront = cfg.crackApertureScale*sqrt(cfg.crackFrontStart);
    % Start a little past the singular point and cap the rate at the speed
    % reached there, so the integration is bounded from the first step.
    parameters.frontStartOffset = cfg.crackFrontStart*(1 + 1e-4);
    startDenominator = cfg.crackFrontStart^-0.5 - parameters.frontStartOffset^-0.5;
    parameters.maximumFrontSpeed = parameters.mobility/ ...
        (parameters.frontStartOffset*startDenominator);
    parameters.numberDensity = cfg.numberDensity;
    parameters.outerRadius = cfg.capsuleOuterRadius;
    parameters.innerRadius = cfg.capsuleInnerRadius;
    parameters.capsuleOffset = 0;
    parameters.targetVolume = (2/3)*cfg.crackApertureScale*cfg.crackDepth* ...
        (cfg.crackMouthPosition^1.5-cfg.crackFrontStart^1.5);
    parameters.meanTargetAperture = parameters.targetVolume/ ...
        ((cfg.crackMouthPosition-cfg.crackFrontStart)*cfg.crackDepth);
end

function buildBlocks(modelName, layout, p)
%BUILDBLOCKS Create every block of the chain.
    add_block("simulink/Sources/Ramp", modelName + "/AppliedLoadRamp", ...
        Position=[layout.x, layout.y, layout.x+40, layout.y+40], ...
        Slope=num2str(p.stressIntensity/p.rampTime, "%.10g"), ...
        Start="0", InitialOutput="0");

    add_block("simulink/Commonly Used Blocks/Saturation", modelName + "/AppliedLoad", ...
        Position=position(layout, 0, 0), ...
        UpperLimit=num2str(p.stressIntensity, "%.10g"), LowerLimit="0");

    addFunctionBlock(modelName, "CrackField", position(layout, 1, 0), [ ...
        "function p = fcn(KI)"
        "%#codegen"
        sprintf("d = %.12g;", p.distance)
        "p = KI/sqrt(2*pi*d);"
        "end"]);

    addFunctionBlock(modelName, "CapsuleEncounter", position(layout, 1, 1), [ ...
        "function gate = fcn(p)"
        "%#codegen"
        sprintf("offset = %.12g;", p.capsuleOffset)
        sprintf("outerRadius = %.12g;", p.outerRadius)
        sprintf("innerRadius = %.12g;", p.innerRadius)
        "% The crack activates a capsule only when it breaches the core."
        "encountered = abs(offset) < outerRadius;"
        "coreBreached = abs(offset) < innerRadius;"
        "gate = double(encountered && coreBreached);"
        "end"]);

    addFunctionBlock(modelName, "CrackPlaneStressTransfer", position(layout, 2, 0), [ ...
        "function tn = fcn(p)"
        "%#codegen"
        "% Explicit identity transfer of crack-plane p to normalized shell coefficient."
        sprintf("c0OverP = %.12g;", 1)
        "tn = c0OverP*p;"
        "end"]);

    add_block("simulink/Math Operations/Gain", modelName + "/ThreeRegionShellMechanics", ...
        Position=position(layout, 3, 0), ...
        Gain=num2str(p.stressCoefficient, "%.12g"));

    buildRuptureLatch(modelName, position(layout, 4, 0), p.strength);

    addFunctionBlock(modelName, "Release", position(layout, 5, 0), [ ...
        "function Vrelease = fcn(ruptured)"
        "%#codegen"
        "% Physical mode requires irreversible rupture; decoupled mode is a numerical benchmark."
        sprintf("decoupled = %d;", p.releaseMode == "decoupled_benchmark")
        sprintf("available = %.12g;", p.availableVolume)
        "Vrelease = available*double(decoupled || ruptured > 0);"
        "end"]);

    addFunctionBlock(modelName, "TransportRate", position(layout, 6, 0), [ ...
        "function dLdt = fcn(L, Vrelease)"
        "%#codegen"
        sprintf("A = %.12g;", p.mobility)
        sprintf("x0 = %.12g;", p.frontStart)
        sprintf("Lmax = %.12g;", p.finalLength)
        "% Distributed lubrication resistance. The front cannot advance before"
        "% release, and halts when the released volume is spent."
        "if Vrelease <= 0 || L >= Lmax"
        "    dLdt = 0;"
        "    return"
        "end"
        sprintf("dLdtMax = %.12g;", p.maximumFrontSpeed)
        "% dL/dt diverges as L approaches x0. The singularity is integrable, so"
        "% the front does leave it in finite time, but a solver started exactly"
        "% on it takes vanishing steps and never advances. The rate is capped at"
        "% the speed reached a small distance in, which bounds the stiffness"
        "% without changing the trajectory anywhere the front actually spends time."
        "Lsafe = max(L, x0*(1 + 1e-9));"
        "denominator = x0^-0.5 - Lsafe^-0.5;"
        "if denominator <= 0"
        "    dLdt = dLdtMax;"
        "else"
        "    dLdt = min(A/(Lsafe*denominator), dLdtMax);"
        "end"
        "end"]);

    add_block("simulink/Continuous/Integrator", modelName + "/TaperedCrackTransport", ...
        Position=position(layout, 7, 0), ...
        InitialCondition=num2str(p.frontStart, "%.12g"), ...
        LimitOutput="on", UpperSaturationLimit=num2str(p.finalLength, "%.12g"), ...
        LowerSaturationLimit=num2str(p.frontStart, "%.12g"));

    addFunctionBlock(modelName, "FiniteReservoir", position(layout, 8, 0), [ ...
        "function [Vremaining, Vdelivered] = fcn(L)"
        "%#codegen"
        sprintf("k = %.12g;", p.apertureScale)
        sprintf("x0 = %.12g;", p.frontStart)
        sprintf("depth = %.12g;", p.depth)
        sprintf("Vcore = %.12g;", p.coreVolume)
        "Vdelivered = (2/3)*k*(L^1.5 - x0^1.5)*depth;"
        "Vdelivered = max(Vdelivered, 0);"
        "Vremaining = max(Vcore - Vdelivered, 0);"
        "end"]);

    addFunctionBlock(modelName, "Healing", position(layout, 9, 0), [ ...
        "function coverage = fcn(Vdelivered, L)"
        "%#codegen"
        sprintf("x0 = %.12g;", p.frontStart)
        sprintf("w0 = %.12g;", p.apertureAtFront)
        sprintf("depth = %.12g;", p.depth)
        "fillLength = max(L - x0, 0);"
        sprintf("crackVolume = %.12g;", p.targetVolume)
        "if crackVolume <= 0"
        "    coverage = 0;"
        "else"
        "    coverage = min(1, Vdelivered/crackVolume);"
        "end"
        "end"]);

    add_block("simulink/Math Operations/Gain", modelName + "/MulticapsulePopulation", ...
        Position=position(layout, 10, 0), ...
        Gain=num2str(p.numberDensity*2*p.innerRadius, "%.12g"));

    addFunctionBlock(modelName, "HealingCoverage", position(layout, 11, 0), [ ...
        "function out = fcn(activated)"
        "%#codegen"
        "% Coverage is a volume-filling upper bound and is clamped accordingly."
        sprintf("targetAperture = %.12g;", p.meanTargetAperture)
        "out = min(1, activated/targetAperture);"
        "end"]);

    outputs = ["sigma1_out", "ruptured_out", "Vrelease_out", "Vremaining_out", ...
        "L_front_out", "Vdelivered_out", "coverage_out", "population_coverage_out"];
    for i = 1:numel(outputs)
        add_block("simulink/Sinks/To Workspace", modelName + "/" + outputs(i), ...
            Position=position(layout, 12, i - 1), ...
            VariableName=char(outputs(i)), SaveFormat="Structure With Time");
    end
    add_block("simulink/Sinks/Scope", modelName + "/TransportScope", ...
        Position=position(layout, 13, 0));
end

function buildRuptureLatch(modelName, blockPosition, strength)
%BUILDRUPTURELATCH Irreversible rupture latch built from Simulink blocks.
%   Rupture is irreversible: once the shell fails it stays failed even if the
%   load later falls, so a bare comparison is not enough.
%
%   The obvious implementation, a persistent flag inside a MATLAB Function
%   block, is ILLEGAL in a block with continuous sample time, because a
%   continuous solver evaluates the block repeatedly within a step and at
%   rejected steps, so a hidden latched state would depend on the solver's
%   internal trial points rather than on simulated time. Simulink rejects it
%   outright. The supported construction is a Memory block in an OR feedback
%   loop: Memory holds the value from the last accepted major step, so the latch
%   advances only with simulated time.
    subsystem = modelName + "/Rupture";
    add_block("built-in/Subsystem", subsystem, Position=blockPosition);
    % A new subsystem may or may not come with a default In1-Out1 pair
    % depending on the release, so clear whatever is actually there rather than
    % assuming either shape.
    existingLines = find_system(subsystem, SearchDepth=1, FindAll="on", Type="line");
    for i = 1:numel(existingLines)
        delete_line(existingLines(i));
    end
    existingBlocks = find_system(subsystem, SearchDepth=1, Type="Block");
    for i = 1:numel(existingBlocks)
        if ~strcmp(existingBlocks{i}, char(subsystem))
            delete_block(existingBlocks{i});
        end
    end

    add_block("simulink/Sources/In1", subsystem + "/sigma1", Position=[30, 40, 60, 54]);
    add_block("simulink/Sources/In1", subsystem + "/gate", Position=[30, 110, 60, 124]);
    add_block("simulink/Sources/Constant", subsystem + "/Strength", ...
        Position=[30, 70, 90, 94], Value=num2str(strength, "%.12g"));
    add_block("simulink/Logic and Bit Operations/Relational Operator", ...
        subsystem + "/Exceeded", Position=[130, 45, 160, 85], Operator=">=");
    add_block("simulink/Logic and Bit Operations/Logical Operator", ...
        subsystem + "/Gated", Position=[200, 60, 230, 100], Operator="AND", Inputs="2");
    add_block("simulink/Logic and Bit Operations/Logical Operator", ...
        subsystem + "/Latch", Position=[280, 60, 310, 100], Operator="OR", Inputs="2");
    add_block("simulink/Discrete/Memory", subsystem + "/Held", ...
        Position=[280, 140, 320, 180], InitialCondition="0");
    add_block("simulink/Signal Attributes/Data Type Conversion", ...
        subsystem + "/ToDouble", Position=[360, 65, 400, 95], OutDataTypeStr="double");
    add_block("simulink/Sinks/Out1", subsystem + "/ruptured", Position=[440, 73, 470, 87]);

    add_line(subsystem, "sigma1/1", "Exceeded/1", autorouting="smart");
    add_line(subsystem, "Strength/1", "Exceeded/2", autorouting="smart");
    add_line(subsystem, "Exceeded/1", "Gated/1", autorouting="smart");
    add_line(subsystem, "gate/1", "Gated/2", autorouting="smart");
    add_line(subsystem, "Gated/1", "Latch/1", autorouting="smart");
    add_line(subsystem, "Held/1", "Latch/2", autorouting="smart");
    add_line(subsystem, "Latch/1", "Held/1", autorouting="smart");
    add_line(subsystem, "Latch/1", "ToDouble/1", autorouting="smart");
    add_line(subsystem, "ToDouble/1", "ruptured/1", autorouting="smart");
end

function connectChain(modelName)
%CONNECTCHAIN Wire the blocks in the order of the physical chain.
    connect(modelName, "AppliedLoadRamp/1", "AppliedLoad/1");
    connect(modelName, "AppliedLoad/1", "CrackField/1");
    connect(modelName, "CrackField/1", "CapsuleEncounter/1");
    connect(modelName, "CrackField/1", "CrackPlaneStressTransfer/1");
    connect(modelName, "CrackPlaneStressTransfer/1", "ThreeRegionShellMechanics/1");
    connect(modelName, "ThreeRegionShellMechanics/1", "Rupture/1");
    connect(modelName, "CapsuleEncounter/1", "Rupture/2");
    connect(modelName, "Rupture/1", "Release/1");
    connect(modelName, "TaperedCrackTransport/1", "TransportRate/1");
    connect(modelName, "Release/1", "TransportRate/2");
    connect(modelName, "TransportRate/1", "TaperedCrackTransport/1");
    connect(modelName, "TaperedCrackTransport/1", "FiniteReservoir/1");
    connect(modelName, "FiniteReservoir/2", "Healing/1");
    connect(modelName, "TaperedCrackTransport/1", "Healing/2");
    connect(modelName, "FiniteReservoir/2", "MulticapsulePopulation/1");
    connect(modelName, "MulticapsulePopulation/1", "HealingCoverage/1");

    connect(modelName, "ThreeRegionShellMechanics/1", "sigma1_out/1");
    connect(modelName, "Rupture/1", "ruptured_out/1");
    connect(modelName, "Release/1", "Vrelease_out/1");
    connect(modelName, "FiniteReservoir/1", "Vremaining_out/1");
    connect(modelName, "TaperedCrackTransport/1", "L_front_out/1");
    connect(modelName, "FiniteReservoir/2", "Vdelivered_out/1");
    connect(modelName, "Healing/1", "coverage_out/1");
    connect(modelName, "HealingCoverage/1", "population_coverage_out/1");
    connect(modelName, "TaperedCrackTransport/1", "TransportScope/1");
end

function connect(modelName, source, destination)
%CONNECT Add one signal line with automatic routing.
    add_line(modelName, source, destination, autorouting="smart");
end

function configureSolver(modelName, stopTime)
%CONFIGURESOLVER Stiff variable-step solver with a tight absolute tolerance.
%   The integrator's state is the front position, of order 1e-4 m, so the
%   absolute tolerance is set relative to THAT, not to the reservoir volume.
%   An earlier setting of 1e-18, chosen by looking at the volume instead of the
%   state, made the solver take vanishing steps and effectively hang: at 1e-18
%   the tolerance was fourteen orders of magnitude below the quantity being
%   integrated.
    set_param(modelName, Solver="ode15s", SolverType="Variable-step", ...
        RelTol="1e-6", AbsTol="1e-10", MaxStep="auto", ...
        StartTime="0", StopTime=num2str(stopTime, "%.12g"), ...
        SaveTime="on", TimeSaveName="tout", SaveFormat="StructureWithTime", ...
        SignalLogging="on", SignalLoggingName="twinSignals", ...
        ReturnWorkspaceOutputs="on");
end

function addFunctionBlock(modelName, name, blockPosition, codeLines)
%ADDFUNCTIONBLOCK Add a MATLAB Function block carrying the supplied body.
    blockPath = modelName + "/" + name;
    add_block("simulink/User-Defined Functions/MATLAB Function", blockPath, ...
        Position=blockPosition);
    root = sfroot();
    chart = root.find("-isa", "Stateflow.EMChart", "Path", char(blockPath));
    chart.Script = char(join(string(codeLines), newline));
end

function value = position(layout, column, row)
%POSITION Grid position for a block at the given column and row.
    x = layout.x + column*layout.dx;
    y = layout.y + row*layout.dy;
    value = [x, y, x + layout.w, y + layout.h];
end

function closeIfLoaded(modelName)
%CLOSEIFLOADED Close the model without saving if it is still loaded.
    if bdIsLoaded(modelName)
        close_system(modelName, 0);
    end
end
