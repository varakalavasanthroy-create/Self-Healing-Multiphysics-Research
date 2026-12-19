function screening = morrisScreening(model, register, options)
%MORRISSCREENING Morris elementary-effects screening of a model.
%   SCREENING = MORRISSCREENING(MODEL, REGISTER) returns mu, muStar and sigma
%   for every parameter.
%
%   Reading the result
%     muStar large, sigma small   influential and close to linear
%     muStar large, sigma large   influential with interactions or nonlinearity
%     muStar small, sigma small   can be fixed at any value in its interval
%   muStar rather than mu is the ranking statistic, because mu cancels effects
%   of opposite sign and can report a strongly influential parameter as inert.
    arguments
        model function_handle
        register table
        options.Trajectories (1,1) double {mustBePositive} = 60
        options.Levels (1,1) double {mustBePositive} = 8
        options.ResponseIndex (1,1) double {mustBePositive} = 1
        options.Seed (1,1) double = 1
    end
    dimension = height(register);
    delta = options.Levels/(2*(options.Levels - 1));
    generator = RandStream("threefry", Seed=options.Seed);
    effects = zeros(options.Trajectories, dimension);

    % Every random draw is made up front, in a fixed order. Drawing inside the
    % trajectory loop would make the result depend on the order the workers
    % happen to execute in, so the same seed would stop reproducing the same
    % screening. Hoisting it keeps serial and parallel runs bit-identical.
    baseGrid = zeros(options.Trajectories, dimension);
    orderGrid = zeros(options.Trajectories, dimension);
    for t = 1:options.Trajectories
        draw = floor(rand(generator, 1, dimension)*options.Levels)/(options.Levels - 1);
        baseGrid(t, :) = min(draw, 1 - delta);
        orderGrid(t, :) = randperm(generator, dimension);
    end

    % Each trajectory costs dimension+1 model evaluations, so the effective
    % workload is larger than the trajectory count alone suggests.
    workers = parallelWorkers(Iterations=options.Trajectories*(dimension + 1));
    responseIndex = options.ResponseIndex;
    parfor (t = 1:options.Trajectories, workers)
        base = baseGrid(t, :);
        order = orderGrid(t, :);
        rowEffects = zeros(1, dimension);
        current = base;
        currentResponse = evaluate(model, current, register, responseIndex);
        for step = 1:dimension
            j = order(step);
            next = current;
            next(j) = min(current(j) + delta, 1);
            if next(j) == current(j)
                next(j) = max(current(j) - delta, 0);
            end
            stepSize = next(j) - current(j);
            nextResponse = evaluate(model, next, register, responseIndex);
            if stepSize ~= 0
                rowEffects(j) = (nextResponse - currentResponse)/stepSize;
            end
            current = next;
            currentResponse = nextResponse;
        end
        effects(t, :) = rowEffects;
    end

    parameter = register.name;
    mu = mean(effects, 1)';
    muStar = mean(abs(effects), 1)';
    sigma = std(effects, 0, 1)';
    screening = table(parameter, mu, muStar, sigma);
    screening = sortrows(screening, "muStar", "descend");
    screening.Properties.UserData = struct("trajectories", options.Trajectories, ...
        "levels", options.Levels, ...
        "note", "muStar is the ranking statistic; mu alone cancels effects of opposite sign.");
end

function value = evaluate(model, unitPoint, register, responseIndex)
%EVALUATE Map a unit point to physical values and evaluate the model.
    physical = zeros(1, height(register));
    for j = 1:height(register)
        lower = register.lower(j);
        upper = register.upper(j);
        if register.distribution(j) == "loguniform"
            physical(j) = exp(log(lower) + (log(upper) - log(lower))*unitPoint(j));
        else
            physical(j) = lower + (upper - lower)*unitPoint(j);
        end
    end
    response = model(physical);
    value = response(responseIndex);
end
