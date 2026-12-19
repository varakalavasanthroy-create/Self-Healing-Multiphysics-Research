function sensitivity = distributionShapeSensitivity(cfg, options)
%DISTRIBUTIONSHAPESENSITIVITY Cost of assuming a distribution family for p(D).
%   SENSITIVITY = DISTRIBUTIONSHAPESENSITIVITY(CFG) samples normal, lognormal
%   and gamma families with identical mean and coefficient of variation and
%   compares their tails.
%
%   The mean and the CV are what EV-E03 reports; the SHAPE was never measured
%   and is a tier-E modelling assumption. The three families agree on the mean
%   by construction and diverge strongly in the far tail, which is precisely the
%   region that controls rare large capsules. The normal family additionally
%   admits negative diameters and is rejected on physical grounds.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Samples (1,1) double {mustBePositive} = 4e5
        options.Seed (1,1) double = 4
    end
    meanValue = cfg.capsuleDiameter;
    cv = cfg.diameterCv;
    sd = meanValue*cv;
    n = round(options.Samples);
    generator = RandStream("threefry", Seed=options.Seed);

    sigma = sqrt(log(1 + cv^2));
    mu = log(meanValue) - 0.5*sigma^2;
    samples = struct( ...
        "normal", meanValue + sd*randn(generator, n, 1), ...
        "lognormal", exp(mu + sigma*randn(generator, n, 1)), ...
        "gamma", gamrnd(1/cv^2, meanValue*cv^2, n, 1));

    families = string(fieldnames(samples));
    sampleMean = zeros(numel(families), 1);
    p95 = zeros(numel(families), 1);
    p99 = zeros(numel(families), 1);
    p999 = zeros(numel(families), 1);
    negativeFraction = zeros(numel(families), 1);
    for i = 1:numel(families)
        x = samples.(families(i));
        sampleMean(i) = mean(x);
        p95(i) = prctile(x, 95);
        p99(i) = prctile(x, 99);
        p999(i) = prctile(x, 99.9);
        negativeFraction(i) = mean(x < 0);
    end
    sensitivity = table(families, sampleMean, p95, p99, p999, negativeFraction, ...
        VariableNames=["family", "mean", "p95", "p99", "p999", "negativeFraction"]);
    spread = (max(p999) - min(p999))/min(p999);
    sensitivity.Properties.UserData = struct("p999Spread", spread, ...
        "note", sprintf("Identical mean and CV; the 99.9th percentile differs by %.1f " + ...
        "percent across families. Distribution SHAPE is a tier-E assumption (A-07), " + ...
        "not evidence. The normal family admits negative diameters and is rejected.", ...
        spread*100));
end
