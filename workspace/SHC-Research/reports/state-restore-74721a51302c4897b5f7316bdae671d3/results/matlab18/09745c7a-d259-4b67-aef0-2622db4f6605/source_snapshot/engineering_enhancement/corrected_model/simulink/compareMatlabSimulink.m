function comparison = compareMatlabSimulink(cfg, options)
%COMPAREMATLABSIMULINK Automatic MATLAB versus Simulink comparison and GO gate.
%   COMPARISON = COMPAREMATLABSIMULINK(CFG) simulates the Simulink model and
%   compares its outputs against the MATLAB pipeline on the required quantities:
%   shell stress, rupture, released volume, reservoir volume, transport distance,
%   transport time and healing coverage. It reports absolute error, relative
%   error, RMSE and maximum error, and returns an automatic PASS or FAIL.
%
%   When Simulink is unavailable this function returns STATUS "NOT_EXECUTED"
%   with every error field set to NaN. It NEVER substitutes another model's
%   output for the Simulink output, and it never reports a comparison that did
%   not take place.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Tolerance (1,1) double {mustBePositive} = 0.02
        options.ModelFile (1,1) string = fullfile(projectRoot(), "simulink", ...
            "SelfHealingMicrocapsuleTwin.slx")
    end
    quantity = ["shell stress"; "rupture indicator"; "release volume"; ...
        "reservoir volume"; "transport distance"; "delivered volume"; "healing coverage"];
    comparison.quantity = quantity;
    comparison.tolerance = options.Tolerance;

    hasSimulink = ~isempty(ver("simulink")) && license("test", "Simulink") == 1;
    if ~hasSimulink
        comparison.status = "NOT_EXECUTED";
        comparison.reason = "Simulink is not installed or not licensed in this MATLAB session.";
        nanColumn = nan(numel(quantity), 1);
        comparison.table = table(quantity, nanColumn, nanColumn, nanColumn, nanColumn, ...
            repmat("NOT EXECUTED", numel(quantity), 1), ...
            VariableNames=["quantity", "matlab", "simulink", "absoluteError", ...
            "relativeError", "verdict"]);
        comparison.rmse = NaN;
        comparison.maxError = NaN;
        comparison.gate = "NOT EXECUTED";
        return
    end

    twin = runSelfHealingDigitalTwin(cfg, RunPopulation=false, ReleaseMode="decoupled_benchmark");
    % The model must be (re)built for THIS cfg before simulating: block
    % parameters are numeric constants baked in at build time (see
    % modelParameters in buildSelfHealingSimulinkModel.m), not read from the
    % base workspace at run time, so simulating a stale .slx built under a
    % different cfg silently compares against the wrong parameters. The old
    % assignin("base","shmConfig",cfg) had no effect on the built model and is
    % removed.
    built = buildSelfHealingSimulinkModel(cfg, ReleaseMode="decoupled_benchmark");
    options.ModelFile = built.modelFile;
    simulationOutput = sim(options.ModelFile);

    % "rupture probability" is compared against ruptured_out, which the
    % Simulink diagram computes as a DETERMINISTIC threshold latch
    % (sigma1 >= strength, see buildRuptureLatch) -- the same criterion as
    % principalStressFailure, not the Weibull failure PROBABILITY
    % (twin.rupture.band.nominal, continuous on [0,1]). Comparing a
    % probability against a 0/1 latch is a category error that would read as
    % a large discrepancy even with a perfectly faithful Simulink model, so
    % the MATLAB-side reference here is the deterministic verdict the two
    % sides actually share.
    matlabValue = [twin.shellStress.maxPrincipal.value; double(twin.shellStress.maxPrincipal.value >= cfg.shellSigma0Nominal); ...
        twin.release.volume; cfg.coreVolume - twin.transport.ledger.releasedVolume; ...
        twin.transport.ledger.finalLength; twin.transport.ledger.releasedVolume; ...
        twin.healing.coverage.fraction];
    simulinkValue = extractSimulinkOutputs(simulationOutput, numel(quantity));

    absoluteError = abs(simulinkValue - matlabValue);
    relativeError = absoluteError./max(abs(matlabValue), eps);
    verdict = repmat("FAIL", numel(quantity), 1);
    verdict(relativeError < options.Tolerance) = "PASS";

    comparison.status = "EXECUTED";
    comparison.reason = "Explicit decoupled numerical benchmark simulated; physical release coupling is not certified.";
    comparison.releaseMode = "decoupled_benchmark";
    comparison.table = table(quantity, matlabValue, simulinkValue, absoluteError, ...
        relativeError, verdict, ...
        VariableNames=["quantity", "matlab", "simulink", "absoluteError", ...
        "relativeError", "verdict"]);
    comparison.rmse = sqrt(mean(relativeError.^2));
    comparison.maxError = max(relativeError);
    if all(verdict == "PASS")
        comparison.gate = "GREEN";
    elseif comparison.maxError < 5*options.Tolerance
        comparison.gate = "AMBER";
    else
        comparison.gate = "RED";
    end
end

function values = extractSimulinkOutputs(simulationOutput, count)
%EXTRACTSIMULINKOUTPUTS Read the logged final values from a simulation result.
    values = nan(count, 1);
    names = ["sigma1_out", "ruptured_out", "Vrelease_out", "Vremaining_out", ...
        "L_front_out", "Vdelivered_out", "coverage_out"];
    for i = 1:min(count, numel(names))
        if isprop(simulationOutput, names(i)) || isfield(simulationOutput, names(i))
            signal = simulationOutput.(names(i));
            if isstruct(signal) && isfield(signal, "signals")
                values(i) = signal.signals.values(end);
            elseif isnumeric(signal)
                values(i) = signal(end);
            end
        end
    end
end
