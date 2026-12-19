function [workerCount, poolInfo] = parallelWorkers(options)
%PARALLELWORKERS Number of parallel workers to use, or zero for serial execution.
%   [N, INFO] = PARALLELWORKERS() returns the number of workers available for a
%   PARFOR loop. It returns 0 when Parallel Computing Toolbox is unavailable,
%   unlicensed, or disabled by the caller.
%
%   The zero is the whole point. MATLAB's PARFOR (I = 1:N, WORKERS) form runs
%   serially in the client when WORKERS is 0, without requiring the toolbox. So
%   every loop in this project is written once, as
%
%       workers = parallelWorkers();
%       parfor (i = 1:n, workers)
%           ...
%       end
%
%   and runs unchanged whether or not the toolbox is installed. There is no
%   duplicated serial branch to drift out of step with the parallel one, and the
%   project never becomes dependent on PARFOR.
    arguments
        options.Enable (1,1) logical = true
        options.MaxWorkers (1,1) double = Inf
        options.StartPool (1,1) logical = false
        options.Iterations (1,1) double = Inf
        options.MinimumIterations (1,1) double = 500
    end
    poolInfo.requested = options.Enable;
    poolInfo.toolboxInstalled = any(strcmpi({ver().Name}, "Parallel Computing Toolbox"));
    try
        poolInfo.licensed = license("test", "Distrib_Computing_Toolbox") == 1;
    catch
        poolInfo.licensed = false;
    end
    poolInfo.available = poolInfo.toolboxInstalled && poolInfo.licensed;

    % Below a few hundred iterations the per-iteration dispatch overhead costs
    % more than the work it distributes. Measured on this project's quantity of
    % interest with four workers: 0.40x at 200 iterations, 2.2x at 1000, 3.1x at
    % 12000. Returning zero here keeps small loops in the client rather than
    % making them slower in the name of parallelism.
    poolInfo.iterations = options.Iterations;
    poolInfo.minimumIterations = options.MinimumIterations;
    tooSmall = options.Iterations < options.MinimumIterations;
    if tooSmall
        workerCount = 0;
        poolInfo.poolSize = 0;
        poolInfo.mode = "serial";
        poolInfo.reason = sprintf("%g iterations is below the %g-iteration threshold; " + ...
            "parallel dispatch would cost more than it saves", ...
            options.Iterations, options.MinimumIterations);
        return
    end

    if ~options.Enable || ~poolInfo.available
        workerCount = 0;
        poolInfo.poolSize = 0;
        poolInfo.mode = "serial";
        if ~poolInfo.available
            poolInfo.reason = "Parallel Computing Toolbox not available; running serially";
        else
            poolInfo.reason = "parallel execution disabled by the caller";
        end
        return
    end

    pool = gcp("nocreate");
    if isempty(pool) && options.StartPool
        pool = parpool("Processes");
    end
    if isempty(pool)
        % A pool will be started automatically by parfor if the preference
        % allows it; report the cluster size as the usable worker count.
        try
            cluster = parcluster("Processes");
            workerCount = min(cluster.NumWorkers, options.MaxWorkers);
        catch
            workerCount = 0;
        end
        poolInfo.poolSize = 0;
    else
        workerCount = min(pool.NumWorkers, options.MaxWorkers);
        poolInfo.poolSize = pool.NumWorkers;
    end
    poolInfo.mode = "parallel";
    poolInfo.reason = sprintf("using up to %d workers", workerCount);
end
