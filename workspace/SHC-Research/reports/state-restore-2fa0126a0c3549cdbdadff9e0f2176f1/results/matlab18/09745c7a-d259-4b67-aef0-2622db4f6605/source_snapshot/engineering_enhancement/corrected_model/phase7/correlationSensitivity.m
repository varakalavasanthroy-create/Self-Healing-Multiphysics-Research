function sensitivity = correlationSensitivity(cfg, options)
%CORRELATIONSENSITIVITY Effect of the assumed diameter-thickness correlation.
%   SENSITIVITY = CORRELATIONSENSITIVITY(CFG) samples the population at several
%   correlation levels and reports the recovered correlation and the resulting
%   thickness statistics.
%
%   The correlation is a USER-SUPPLIED SENSITIVITY INPUT. EV-B05 is a single SEM
%   measurement, so no correlation between capsule diameter and shell thickness
%   has ever been measured for this system, and no value here may be described
%   as calibrated.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Levels (1,:) double = [0.0, 0.3, 0.6, 0.9]
        options.Samples (1,1) double {mustBePositive} = 2e5
        options.Seed (1,1) double = 3
    end
    requested = options.Levels(:);
    recovered = zeros(numel(requested), 1);
    meanDiameter = zeros(numel(requested), 1);
    p95Diameter = zeros(numel(requested), 1);
    p95Thickness = zeros(numel(requested), 1);
    meanThicknessRatio = zeros(numel(requested), 1);
    for i = 1:numel(requested)
        population = CapsulePopulation(cfg, Correlation=requested(i));
        generator = RandStream("threefry", Seed=options.Seed);
        [diameter, thickness] = sample(population, options.Samples, generator);
        correlationMatrix = corrcoef(diameter, thickness);
        recovered(i) = correlationMatrix(1, 2);
        meanDiameter(i) = mean(diameter);
        p95Diameter(i) = prctile(diameter, 95);
        p95Thickness(i) = prctile(thickness, 95);
        meanThicknessRatio(i) = mean(thickness./(diameter/2));
    end
    sensitivity = table(requested, recovered, meanDiameter, p95Diameter, ...
        p95Thickness, meanThicknessRatio);
    sensitivity.Properties.UserData = struct("calibrated", false, ...
        "note", "Correlation is a USER-SUPPLIED SENSITIVITY INPUT, never calibrated (DG-15).");
end
