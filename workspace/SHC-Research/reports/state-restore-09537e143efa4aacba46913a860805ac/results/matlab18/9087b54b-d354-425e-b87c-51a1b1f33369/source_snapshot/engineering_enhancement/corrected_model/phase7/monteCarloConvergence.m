function convergence = monteCarloConvergence(population, levels, options)
%MONTECARLOCONVERGENCE Convergence of population statistics with sample size.
%   CONVERGENCE = MONTECARLOCONVERGENCE(POP, LEVELS) samples the population at
%   each level and reports the mean, its 95 percent confidence half-width, the
%   95th percentile and the realised correlation.
%
%   A confidence half-width is reported at every level so the convergence claim
%   is quantitative. A statement that a statistic has converged at some sample
%   size is only meaningful alongside the width of the interval at that size,
%   and a result computed at one sample size never licenses a convergence claim
%   at a larger one.
    arguments
        population (1,1) CapsulePopulation
        levels (1,:) double
        options.Seed (1,1) double = 11
    end
    levels = round(levels(:));
    sampleCount = levels;
    meanDiameter = zeros(numel(levels), 1);
    ci95HalfWidth = zeros(numel(levels), 1);
    p95Diameter = zeros(numel(levels), 1);
    sampleCorrelation = zeros(numel(levels), 1);
    relativeChange = zeros(numel(levels), 1);
    for i = 1:numel(levels)
        generator = RandStream("threefry", Seed=options.Seed);
        stats = statistics(population, levels(i), generator);
        meanDiameter(i) = stats.diameterMean;
        ci95HalfWidth(i) = stats.meanCi95HalfWidth;
        p95Diameter(i) = stats.diameterP95;
        sampleCorrelation(i) = stats.sampleCorrelation;
        if i == 1
            relativeChange(i) = NaN;
        else
            relativeChange(i) = abs(meanDiameter(i) - meanDiameter(i - 1))/meanDiameter(i - 1);
        end
    end
    convergence = table(sampleCount, meanDiameter, ci95HalfWidth, p95Diameter, ...
        sampleCorrelation, relativeChange);
    convergence.Properties.UserData = struct( ...
        "highestLevel", levels(end), ...
        "note", sprintf("Convergence is demonstrated up to N = %g only. A run at this " + ...
        "size does not establish convergence at any larger size.", levels(end)));
end
