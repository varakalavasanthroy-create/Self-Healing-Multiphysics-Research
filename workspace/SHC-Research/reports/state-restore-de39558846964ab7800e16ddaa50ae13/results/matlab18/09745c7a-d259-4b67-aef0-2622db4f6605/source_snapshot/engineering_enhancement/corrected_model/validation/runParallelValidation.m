function result = runParallelValidation(cfg, options)
%RUNPARALLELVALIDATION Confirm parallel and serial execution agree exactly.
%   RESULT = RUNPARALLELVALIDATION(CFG) runs the same deterministic workload
%   serially and in parallel and compares the results element by element.
%
%   Parallel execution is an optimisation, not a model change: it must produce
%   bit-identical output. Any difference means an order dependence has crept
%   into a loop, which is a defect regardless of how small the discrepancy
%   looks. The comparison is therefore exact, not tolerance-based.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Samples (1,1) double {mustBePositive} = 400
    end
    dependencies = checkDependencies(Verbose=false);
    result.toolboxAvailable = dependencies.hasParallel;
    if ~dependencies.hasParallel
        result.status = "NOT_EXECUTED";
        result.reason = "Parallel Computing Toolbox is not available in this session. " + ...
            "Every loop still runs serially through the same code path.";
        result.identical = NaN;
        return
    end

    register = uncertaintyRegister();
    active = ["shellSigma0"; "shellWeibullM"; "shellThickness"; "capsuleDiameter"; ...
        "shellE"; "crackApertureScale"; "fluidViscosity"; "fluidSurfaceTension"; ...
        "fluidContactAngleDeg"];
    register = register(ismember(register.name, active), :);

    generator = RandStream("threefry", Seed=cfg.seed + 99);
    unitSample = rand(generator, options.Samples, height(register));
    physical = zeros(size(unitSample));
    for j = 1:height(register)
        lower = register.lower(j);
        upper = register.upper(j);
        if register.distribution(j) == "loguniform"
            physical(:, j) = exp(log(lower) + (log(upper) - log(lower))*unitSample(:, j));
        else
            physical(:, j) = lower + (upper - lower)*unitSample(:, j);
        end
    end

    timer = tic;
    serialResult = evaluateBatch(physical, register, cfg, 0);
    result.serialSeconds = toc(timer);

    workers = parallelWorkers(StartPool=true);
    timer = tic;
    parallelResult = evaluateBatch(physical, register, cfg, workers);
    result.parallelSeconds = toc(timer);
    result.workers = workers;

    result.maxAbsoluteDifference = max(abs(serialResult(:) - parallelResult(:)));
    result.identical = isequal(serialResult, parallelResult);
    result.speedup = result.serialSeconds/max(result.parallelSeconds, eps);
    result.status = "EXECUTED";
    guardRequire(result.identical, sprintf("runParallelValidation: parallel and serial " + ...
        "results differ by %.3e - a loop has an order dependence", result.maxAbsoluteDifference));
    result.reason = sprintf("serial and parallel results identical; %.2fx on %d workers", ...
        result.speedup, workers);
end

function responses = evaluateBatch(physical, register, cfg, workers)
%EVALUATEBATCH Evaluate the quantity of interest over a sample matrix.
    n = size(physical, 1);
    responses = zeros(n, 3);
    parfor (i = 1:n, workers)
        responses(i, :) = uncertaintyQuantityOfInterest(physical(i, :), register, cfg);
    end
end
