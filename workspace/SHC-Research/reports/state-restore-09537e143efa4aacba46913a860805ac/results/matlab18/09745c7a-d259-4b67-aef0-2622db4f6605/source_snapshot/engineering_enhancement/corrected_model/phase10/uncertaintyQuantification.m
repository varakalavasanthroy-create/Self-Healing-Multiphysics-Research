function uq = uncertaintyQuantification(cfg, options)
%UNCERTAINTYQUANTIFICATION Global sensitivity and uncertainty propagation.
%   UQ = UNCERTAINTYQUANTIFICATION(CFG) propagates the declared admissible
%   intervals through the model using Latin hypercube sampling, screens the
%   parameters with the Morris elementary-effects method, and decomposes the
%   variance with Sobol indices.
%
%   Method selection. Morris is used first because it is cheap and identifies
%   which parameters can be fixed; Sobol is then applied to the survivors, since
%   a full Sobol decomposition over all parameters costs far more samples than
%   the ranking justifies. No surrogate or machine-learning model is fitted:
%   there is no measured data to fit one to, and fitting a surrogate to the
%   model's own output would add error without adding information.
%
%   Interpretation. These intervals are ADMISSIBLE RANGES for unmeasured
%   quantities, not measured distributions. The output spread is therefore a
%   statement about how much is unknown, not a confidence interval.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Samples (1,1) double {mustBePositive} = min(cfg.mcN, 4000)
        options.MorrisTrajectories (1,1) double {mustBePositive} = 60
        options.SobolBaseSamples (1,1) double {mustBePositive} = 1024
        options.Seed (1,1) double = cfg.seed + 10
    end
    register = uncertaintyRegister();
    active = ["shellSigma0"; "shellWeibullM"; "shellThickness"; "capsuleDiameter"; ...
        "shellE"; "matrixE"; "crackApertureScale"; "fluidViscosity"; "fluidSurfaceTension"; ...
        "fluidContactAngleDeg"];
    register = register(ismember(register.name, active), :);
    uq.register = register;
    dimension = height(register);

    model = @(x) uncertaintyQuantityOfInterest(x, register, cfg);

    % --- Latin hypercube propagation ------------------------------------------
    generator = RandStream("threefry", Seed=options.Seed);
    unitSample = latinHypercube(options.Samples, dimension, generator);
    physicalSample = mapToPhysical(unitSample, register);
    responses = evaluateModel(model, physicalSample);
    uq.samples = physicalSample;
    uq.responses = responses;
    uq.responseNames = ["ruptureProbability", "fillLengthOverD", "shellStressMPa"];

    summaryName = uq.responseNames(:);
    meanValue = mean(responses, 1)';
    sdValue = std(responses, 0, 1)';
    p05 = prctile(responses, 5, 1)';
    p50 = prctile(responses, 50, 1)';
    p95 = prctile(responses, 95, 1)';
    uq.propagation = table(summaryName, meanValue, sdValue, p05, p50, p95, ...
        VariableNames=["response", "mean", "sd", "p05", "p50", "p95"]);

    % --- Morris screening on both responses -------------------------------------
    % Screening a single response would wrongly retire the fluid parameters:
    % viscosity, surface tension and contact angle have no influence at all on
    % shell rupture. They can be inert for reservoir-limited final extent while
    % remaining influential for arrival time. Both selected responses are screened so that
    % a parameter is only fixed when it is inert for every quantity of interest.
    uq.morris = morrisScreening(model, register, ...
        Trajectories=options.MorrisTrajectories, ResponseIndex=1, Seed=options.Seed + 1);
    uq.morrisTransport = morrisScreening(model, register, ...
        Trajectories=options.MorrisTrajectories, ResponseIndex=2, Seed=options.Seed + 3);

    % --- Sobol decomposition on the survivors of each response --------------------
    rankedRupture = sortrows(uq.morris, "muStar", "descend");
    ruptureSurvivors = rankedRupture.parameter(1:min(5, height(rankedRupture)));
    uq.sobolParameters = ruptureSurvivors;
    uq.sobol = sobolIndices(model, register, ruptureSurvivors, ...
        BaseSamples=options.SobolBaseSamples, ResponseIndex=1, Seed=options.Seed + 2);
    uq.sobolClosure = sum(uq.sobol.firstOrder);

    rankedTransport = sortrows(uq.morrisTransport, "muStar", "descend");
    transportSurvivors = rankedTransport.parameter(1:min(4, height(rankedTransport)));
    uq.sobolTransportParameters = transportSurvivors;
    uq.sobolTransport = sobolIndices(model, register, transportSurvivors, ...
        BaseSamples=options.SobolBaseSamples, ResponseIndex=2, Seed=options.Seed + 4);
    uq.sobolTransportClosure = sum(uq.sobolTransport.firstOrder);

    inertEverywhere = intersect( ...
        uq.morris.parameter(uq.morris.muStar < 1e-12), ...
        uq.morrisTransport.parameter(uq.morrisTransport.muStar < 1e-12));
    uq.inertParameters = inertEverywhere;

    uq.note = "Intervals are ADMISSIBLE RANGES for unmeasured quantities, not measured " + ...
        "distributions. The reported spread quantifies how much is unknown; it is not a " + ...
        "confidence interval and must not be read as one.";
    uq.mlNote = "No surrogate or machine-learning model is fitted. There is no measured " + ...
        "data to fit one to, and fitting to the model's own output would add error " + ...
        "without adding information.";
end

function responses = evaluateModel(model, samples)
%EVALUATEMODEL Evaluate the quantity of interest over a sample matrix.
%   PARFOR with a worker count of zero runs the identical loop serially in the
%   client, so this single loop covers both cases and there is no separate
%   serial branch that could drift out of step with the parallel one.
    n = size(samples, 1);
    responses = zeros(n, 3);
    workers = parallelWorkers(Iterations=n);
    parfor (i = 1:n, workers)
        responses(i, :) = model(samples(i, :));
    end
end

function sample = latinHypercube(n, dimension, generator)
%LATINHYPERCUBE Stratified unit-hypercube sample without the Statistics toolbox.
    sample = zeros(n, dimension);
    for j = 1:dimension
        permutation = randperm(generator, n)';
        sample(:, j) = (permutation - 1 + rand(generator, n, 1))/n;
    end
end

function physical = mapToPhysical(unitSample, register)
%MAPTOPHYSICAL Map a unit-hypercube sample onto the declared intervals.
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
end
