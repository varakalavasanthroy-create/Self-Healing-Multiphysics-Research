function validation = runSimulinkValidation(cfg, options)
%RUNSIMULINKVALIDATION Execute the Simulink model and compare it with MATLAB.
%   VALIDATION = RUNSIMULINKVALIDATION(CFG) builds and simulates the digital
%   twin, compares its outputs against the independently computed MATLAB
%   reference on the seven required quantities, runs a solver convergence study,
%   and returns an automatic gate verdict.
%
%   Compared quantities: shell stress, rupture, released volume, reservoir
%   volume, transport distance, transport time and healing coverage, with
%   absolute error, relative error, RMSE and maximum error.
%
%   If Simulink is unavailable this returns NOT_EXECUTED with every error field
%   NaN. It never substitutes another model's output for Simulink's, and the
%   MATLAB ODE reference is a separate artefact that is never reported here.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Tolerance (1,1) double {mustBePositive} = 0.02
        options.RunConvergence (1,1) logical = true
        options.Rebuild (1,1) logical = true
    end
    validation.label = "SIMULINK DECOUPLED NUMERICAL BENCHMARK";
    validation.physicalCouplingStatus = "NOT_EXECUTED";
    validation.transientConvergenceStatus = "NOT_EXECUTED: existing convergence checks terminal position only";
    quantity = ["shell stress"; "rupture indicator"; "released volume"; ...
        "reservoir volume"; "transport distance"; "transport time"; "healing coverage"];
    validation.quantity = quantity;
    validation.tolerance = options.Tolerance;

    dependencies = checkDependencies(Verbose=false);
    if ~dependencies.hasSimulink
        validation.status = "NOT_EXECUTED";
        validation.reason = "Simulink is not installed or not licensed in this session.";
        nanColumn = nan(numel(quantity), 1);
        validation.table = table(quantity, nanColumn, nanColumn, nanColumn, nanColumn, ...
            repmat("NOT EXECUTED", numel(quantity), 1), ...
            VariableNames=["quantity", "matlab", "simulink", "absoluteError", ...
            "relativeError", "verdict"]);
        validation.rmse = NaN;
        validation.maxError = NaN;
        validation.gate = "NOT EXECUTED";
        validation.convergence = table();
        return
    end

    if options.Rebuild
        build = buildSelfHealingSimulinkModel(cfg, ReleaseMode="decoupled_benchmark");
    else
        build = struct("modelFile", fullfile(projectRoot(), "simulink", ...
            "SelfHealingMicrocapsuleTwin.slx"), "status", "REUSED");
    end
    validation.build = build;

    reference = matlabReference(cfg);
    validation.reference = reference;

    timer = tic;
    simulationOutput = sim(build.modelFile);
    validation.simulationSeconds = toc(timer);
    simulinkValues = readSimulinkOutputs(simulationOutput, cfg);
    validation.simulinkValues = simulinkValues;

    matlabValue = [reference.shellStress; reference.ruptured; reference.releasedVolume; ...
        reference.reservoirVolume; reference.transportDistance; reference.transportTime; ...
        reference.coverage];
    simulinkValue = [simulinkValues.shellStress; simulinkValues.ruptured; ...
        simulinkValues.releasedVolume; simulinkValues.reservoirVolume; ...
        simulinkValues.transportDistance; simulinkValues.transportTime; ...
        simulinkValues.coverage];

    absoluteError = abs(simulinkValue - matlabValue);
    relativeError = absoluteError./max(abs(matlabValue), eps);
    verdict = repmat("FAIL", numel(quantity), 1);
    verdict(relativeError < options.Tolerance) = "PASS";

    validation.status = "EXECUTED";
    validation.table = table(quantity, matlabValue, simulinkValue, absoluteError, ...
        relativeError, verdict, ...
        VariableNames=["quantity", "matlab", "simulink", "absoluteError", ...
        "relativeError", "verdict"]);
    validation.rmse = sqrt(mean(relativeError.^2));
    validation.maxError = max(relativeError);
    if all(verdict == "PASS")
        validation.gate = "GREEN";
    elseif validation.maxError < 5*options.Tolerance
        validation.gate = "AMBER";
    else
        validation.gate = "RED";
    end

    if options.RunConvergence
        validation.convergence = solverConvergence(build.modelFile, reference);
    else
        validation.convergence = table();
    end
end

function reference = matlabReference(cfg)
%MATLABREFERENCE Compute the comparison values from the MATLAB path alone.
%   These come from the same verified modules the phases use, evaluated here
%   independently of anything Simulink does.
    shell = crackTipShellStress(cfg);
    reference.shellStress = shell.maxPrincipal;
    reference.ruptured = double(shell.maxPrincipal >= cfg.shellSigma0Nominal);

    fraction = releaseFraction(cfg.crackApertureScale*sqrt(cfg.crackFrontStart), ...
        cfg.capsuleDiameter);
    reference.releaseFraction = fraction;
    transport = TransportModel(cfg, CoreVolume=cfg.coreVolume*fraction);
    [~, ~, ledger] = run(transport, Steps=cfg.transportSteps);
    reference.releasedVolume = ledger.releasedVolume;
    reference.reservoirVolume = cfg.coreVolume - ledger.releasedVolume;
    reference.transportDistance = ledger.fillLength;
    reference.transportTime = ledger.finalTime;
    reference.finalLength = ledger.finalLength;

    targetLength = cfg.crackMouthPosition-cfg.crackFrontStart;
    meanAperture = (2/3)*cfg.crackApertureScale*(cfg.crackMouthPosition^1.5- ...
        cfg.crackFrontStart^1.5)/targetLength;
    coverage = healingCoverage(ledger.releasedVolume, targetLength, meanAperture, cfg.crackDepth);
    reference.coverage = coverage.fraction;
end

function values = readSimulinkOutputs(simulationOutput, cfg)
%READSIMULINKOUTPUTS Extract the comparison quantities from the simulation.
%   Transport time is taken as the instant the front reaches its final position
%   rather than the simulation stop time, because the model keeps running after
%   the reservoir is spent while the MATLAB reference stops there.
    values.shellStress = finalValue(simulationOutput, "sigma1_out");
    values.ruptured = finalValue(simulationOutput, "ruptured_out");
    values.releasedVolume = finalValue(simulationOutput, "Vdelivered_out");
    values.reservoirVolume = finalValue(simulationOutput, "Vremaining_out");
    frontPosition = signalValues(simulationOutput, "L_front_out");
    frontTime = signalTime(simulationOutput, "L_front_out");
    values.transportDistance = frontPosition(end) - cfg.crackFrontStart;
    settled = find(frontPosition >= frontPosition(end)*(1 - 1e-6), 1, "first");
    % Transport time is measured from simulation start, not from a rupture
    % event: release is decoupled from the discrete rupture latch (see the
    % Release block in buildSelfHealingSimulinkModel.m), so the front starts
    % advancing from t = 0 exactly as TransportModel.exactTime assumes when
    % computing the reference transport time.
    values.transportTime = frontTime(settled) - frontTime(1);
    values.coverage = finalValue(simulationOutput, "coverage_out");
end

function value = finalValue(simulationOutput, name)
%FINALVALUE Last logged sample of a To Workspace signal.
    values = signalValues(simulationOutput, name);
    value = values(end);
end

function values = signalValues(simulationOutput, name)
%SIGNALVALUES Sample values of a logged To Workspace signal.
    raw = fetchLogged(simulationOutput, name);
    if isstruct(raw) && isfield(raw, "signals")
        values = raw.signals.values(:);
    elseif isa(raw, "timeseries")
        values = raw.Data(:);
    else
        values = raw(:);
    end
end

function times = signalTime(simulationOutput, name)
%SIGNALTIME Sample times of a logged To Workspace signal.
    raw = fetchLogged(simulationOutput, name);
    if isstruct(raw) && isfield(raw, "time")
        times = raw.time(:);
    elseif isa(raw, "timeseries")
        times = raw.Time(:);
    else
        times = (1:numel(raw))';
    end
end

function raw = fetchLogged(simulationOutput, name)
%FETCHLOGGED Read one logged variable from the simulation result.
    if isa(simulationOutput, "Simulink.SimulationOutput")
        available = simulationOutput.who;
        guardRequire(any(strcmp(available, name)), ...
            "runSimulinkValidation: the simulation produced no variable named " + name);
        raw = simulationOutput.get(char(name));
    else
        raw = evalin("base", char(name));
    end
end

function convergence = solverConvergence(modelFile, reference)
%SOLVERCONVERGENCE Refine the solver tolerances and check the answer settles.
%   A single run proves nothing about accuracy. Tightening the tolerances and
%   watching the transport distance stop moving is what justifies trusting it.
    relativeTolerances = [1e-5, 1e-6, 1e-7, 1e-8];
    absoluteTolerances = [1e-9, 1e-10, 1e-11, 1e-12];
    levels = numel(relativeTolerances);
    relTol = relativeTolerances(:);
    absTol = absoluteTolerances(:);
    transportDistance = zeros(levels, 1);
    simulationSeconds = zeros(levels, 1);
    [~, modelName] = fileparts(modelFile);
    for i = 1:levels
        timer = tic;
        simulationOutput = sim(modelFile, RelTol=num2str(relTol(i), "%.3g"), ...
            AbsTol=num2str(absTol(i), "%.3g"));
        frontPosition = signalValues(simulationOutput, "L_front_out");
        transportDistance(i) = frontPosition(end);
        simulationSeconds(i) = toc(timer);
    end
    relativeChange = [NaN; abs(diff(transportDistance))./transportDistance(1:end - 1)];
    convergence = table(relTol, absTol, transportDistance, simulationSeconds, relativeChange);
    convergence.Properties.UserData = struct("model", string(modelName), ...
        "finestChange", relativeChange(end), ...
        "converged", relativeChange(end) < 1e-4);
end
