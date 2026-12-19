function sensitivity = materialSensitivity(cfg, options)
%MATERIALSENSITIVITY One-at-a-time sensitivity of shell stress to elastic inputs.
%   SENSITIVITY = MATERIALSENSITIVITY(CFG) perturbs each elastic property by a
%   relative step and reports the normalised sensitivity of the peak shell
%   principal stress. This is a local derivative, not a global variance
%   decomposition; Phase 10 performs the global analysis.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.RelativeStep (1,1) double {mustBePositive} = 0.05
        options.NTheta (1,1) double = 181
        options.NRadial (1,1) double = 15
    end
    baseline = crackTipShellStress(cfg, NTheta=options.NTheta, NRadial=options.NRadial);
    names = ["matrixE", "matrixNu", "shellE", "shellNu", "coreBulkModulus", "shellThickness"];
    relativeSensitivity = zeros(numel(names), 1);
    perturbedValue = zeros(numel(names), 1);
    baseValue = zeros(numel(names), 1);
    for i = 1:numel(names)
        perturbed = cfg;
        baseValue(i) = cfg.(names(i));
        perturbed.(names(i)) = baseValue(i)*(1 + options.RelativeStep);
        perturbed = validate(perturbed);
        stress = crackTipShellStress(perturbed, NTheta=options.NTheta, NRadial=options.NRadial);
        perturbedValue(i) = stress.maxPrincipal;
        relativeSensitivity(i) = ((stress.maxPrincipal - baseline.maxPrincipal)/ ...
            baseline.maxPrincipal)/options.RelativeStep;
    end
    parameter = names(:);
    sensitivity = table(parameter, baseValue, perturbedValue, relativeSensitivity);
    sensitivity = sortrows(sensitivity, "relativeSensitivity", "descend", ...
        ComparisonMethod="abs");
    sensitivity.Properties.UserData = struct("baselineStress", baseline.maxPrincipal, ...
        "relativeStep", options.RelativeStep);
end
