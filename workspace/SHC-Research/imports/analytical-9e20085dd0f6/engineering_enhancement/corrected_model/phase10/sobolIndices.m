function indices = sobolIndices(model, register, parameters, options)
%SOBOLINDICES Saltelli estimator for first-order and total Sobol indices.
%   INDICES = SOBOLINDICES(MODEL, REGISTER, PARAMETERS) decomposes the output
%   variance into the contribution of each listed parameter.
%
%   Parameters not listed are held at their interval midpoint. That is a
%   deliberate restriction: a full decomposition over every parameter costs
%   N*(d + 2) model evaluations, and the Morris screening has already shown
%   which parameters carry negligible effect. Fixing them is cheaper and is
%   stated here rather than hidden.
%
%   INDICES.firstOrder sums to at most one for an additive model; a sum well
%   below one indicates interaction effects, which is why the total-order index
%   is reported alongside it.
    arguments
        model function_handle
        register table
        parameters (:,1) string
        options.BaseSamples (1,1) double {mustBePositive} = 1024
        options.ResponseIndex (1,1) double {mustBePositive} = 1
        options.Seed (1,1) double = 2
    end
    dimension = numel(parameters);
    n = round(options.BaseSamples);
    generator = RandStream("threefry", Seed=options.Seed);

    A = rand(generator, n, dimension);
    B = rand(generator, n, dimension);
    yA = evaluateSet(model, A, register, parameters, options.ResponseIndex);
    yB = evaluateSet(model, B, register, parameters, options.ResponseIndex);

    firstOrder = zeros(dimension, 1);
    totalOrder = zeros(dimension, 1);
    varianceY = var([yA; yB], 1);
    denominator = varianceY;
    if varianceY == 0, denominator = NaN; end
    firstOrderSE = zeros(dimension, 1); totalOrderSE = zeros(dimension, 1);
    for j = 1:dimension
        AB = A;
        AB(:, j) = B(:, j);
        yAB = evaluateSet(model, AB, register, parameters, options.ResponseIndex);
        firstOrder(j) = mean(yB.*(yAB - yA))/denominator;
        totalOrder(j) = mean((yA - yAB).^2)/(2*denominator);
        firstOrderSE(j) = std(yB.*(yAB - yA))/sqrt(n)/denominator;
        totalOrderSE(j) = std((yA - yAB).^2)/sqrt(n)/(2*denominator);
    end

    parameter = parameters;
    if varianceY == 0
        firstOrder(:) = NaN; totalOrder(:) = NaN;
        firstOrderSE(:) = NaN; totalOrderSE(:) = NaN;
    end
    indices = table(parameter, firstOrder, totalOrder, firstOrderSE, totalOrderSE);
    indices = sortrows(indices, "totalOrder", "descend");
    indices.Properties.UserData = struct("baseSamples", n, ...
        "modelEvaluations", n*(dimension + 2), ...
        "outputVariance", varianceY, ...
        "firstOrderSum", sum(firstOrder), ...
        "note", "Parameters outside the listed set are fixed at their interval midpoint.");
end

function y = evaluateSet(model, unitSamples, register, parameters, responseIndex)
%EVALUATESET Evaluate the model over a unit sample matrix.
    n = size(unitSamples, 1);
    y = zeros(n, 1);
    [~, columnIndex] = ismember(parameters, register.name);
    midpoint = zeros(1, height(register));
    for j = 1:height(register)
        if register.distribution(j) == "loguniform"
            midpoint(j) = sqrt(register.lower(j)*register.upper(j));
        else
            midpoint(j) = (register.lower(j) + register.upper(j))/2;
        end
    end
    workers = parallelWorkers(Iterations=n);
    parfor (i = 1:n, workers)
        physical = midpoint;
        for k = 1:numel(parameters)
            j = columnIndex(k);
            lower = register.lower(j);
            upper = register.upper(j);
            if register.distribution(j) == "loguniform"
                physical(j) = exp(log(lower) + (log(upper) - log(lower))*unitSamples(i, k));
            else
                physical(j) = lower + (upper - lower)*unitSamples(i, k);
            end
        end
        response = model(physical);
        y(i) = response(responseIndex);
    end
end
