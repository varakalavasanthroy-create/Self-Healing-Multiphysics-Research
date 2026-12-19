function convergence = transportGridConvergence(transport, options)
%TRANSPORTGRIDCONVERGENCE Convergence of the L-marching integrator.
%   CONVERGENCE = TRANSPORTGRIDCONVERGENCE(TR) refines the marching grid and
%   compares the integrated arrival time against the CLOSED FORM, not against a
%   finer run of the same scheme. Comparing a scheme with itself measures
%   self-consistency, which a scheme with a systematic error passes happily.
    arguments
        transport (1,1) TransportModel
        options.EndLength (1,1) double = 2e-3
        options.BaseSteps (1,1) double {mustBePositive} = 125
        options.Levels (1,1) double {mustBePositive} = 5
    end
    steps = zeros(options.Levels, 1);
    numericTime = zeros(options.Levels, 1);
    exactTime = zeros(options.Levels, 1);
    relativeError = zeros(options.Levels, 1);
    for i = 1:options.Levels
        n = options.BaseSteps*2^(i - 1);
        [~, ~, ledger] = run(transport, Steps=n, EndLength=options.EndLength);
        steps(i) = n;
        numericTime(i) = ledger.finalTime;
        exactTime(i) = transport.exactTime(ledger.finalLength);
        relativeError(i) = abs(numericTime(i) - exactTime(i))/abs(exactTime(i));
    end
    convergence = table(steps, numericTime, exactTime, relativeError);
    convergence.Properties.UserData = struct( ...
        "monotonic", all(diff(relativeError) < 0), ...
        "finestError", relativeError(end), ...
        "reference", "closed-form exactTime, an independent recomputation");
end
