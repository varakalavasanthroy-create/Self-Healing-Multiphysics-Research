function [coefficient, model] = shellStressCoefficient(thicknessRatio, cfg, options)
%SHELLSTRESSCOEFFICIENT Peak shell stress per unit crack-plane stress p.
%   COEFFICIENT = SHELLSTRESSCOEFFICIENT(TOVERR, CFG) returns the ratio of the
%   peak shell principal stress to the crack-plane stress p, as a function of
%   the shell thickness ratio t/R only.
%
%   Why one variable is enough. Linear elasticity on a sphere is scale
%   invariant: the three-region problem depends on the radii only through the
%   ratio a/b, never on the absolute capsule size. For crack-plane loading both
%   parts of the far field are proportional to p,
%       sigma_m = (2 + 2*nu)/3 * p        S = (4*nu - 2)/3 * p
%   so the whole problem is linear in p with a shape factor that depends on t/R
%   and on the material moduli alone. Therefore
%       sigma_1_max = COEFFICIENT(t/R) * p
%   exactly, for any capsule diameter and any standoff distance.
%
%   This is an exact reduction, not a fitted surrogate. It is what lets a
%   Monte Carlo over a capsule population call the real three-region solution
%   rather than a proxy scalar.
%
%   Implementation. The exact solver is evaluated on a fixed grid of t/R and
%   interpolated with a shape-preserving cubic. MODEL.maxInterpolationError
%   reports the interpolation error measured against the exact solver at
%   independent check points, so the cost of interpolating is quantified rather
%   than assumed.
    arguments
        thicknessRatio double
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.ForceRebuild (1,1) logical = false
        options.GridPoints (1,1) double {mustBePositive} = 49
        options.NTheta (1,1) double {mustBePositive} = 181
        options.NRadial (1,1) double {mustBePositive} = 21
        options.Verify (1,1) logical = false
    end
    persistent cached cachedKey
    key = sprintf("%.17g_%.17g_%.17g_%.17g_%.17g_%d_%d_%d_%d", cfg.shellE, cfg.shellNu, ...
        cfg.matrixE, cfg.matrixNu, cfg.coreBulkModulus, options.GridPoints, ...
        options.NTheta, options.NRadial, options.Verify);
    if isempty(cached) || options.ForceRebuild || ~isequal(cachedKey, key)
        cached = buildModel(cfg, options);
        cachedKey = key;
    end
    model = cached;
    guardRequire(all(thicknessRatio(:) >= model.ratioRange(1) - 1e-12) && ...
        all(thicknessRatio(:) <= model.ratioRange(2) + 1e-12), ...
        sprintf("shellStressCoefficient: t/R outside the tabulated range [%.4f, %.4f]", ...
        model.ratioRange(1), model.ratioRange(2)));
    coefficient = interp1(model.thicknessRatio, model.coefficient, ...
        min(max(thicknessRatio, model.ratioRange(1)), model.ratioRange(2)), "pchip");
end

function model = buildModel(cfg, options)
%BUILDMODEL Tabulate the exact coefficient and measure the interpolation error.
    ratios = linspace(0.01, 0.49, options.GridPoints);
    coefficient = zeros(size(ratios));
    for i = 1:numel(ratios)
        coefficient(i) = exactCoefficient(ratios(i), cfg, options);
    end
    model.thicknessRatio = ratios;
    model.coefficient = coefficient;
    model.ratioRange = [ratios(1), ratios(end)];
    model.gridPoints = options.GridPoints;
    model.nTheta = options.NTheta;
    model.nRadial = options.NRadial;
    model.verificationRequested = options.Verify;
    model.reduction = "exact scale invariance: sigma_1_max = coefficient(t/R)*p";

    if options.Verify
        checkRatios = ratios(1) + (ratios(end) - ratios(1))*[0.13, 0.37, 0.58, 0.79, 0.94];
        exactValues = arrayfun(@(x) exactCoefficient(x, cfg, options), checkRatios);
        interpolated = interp1(ratios, coefficient, checkRatios, "pchip");
        model.checkRatios = checkRatios;
        model.exactValues = exactValues;
        model.interpolatedValues = interpolated;
        model.maxInterpolationError = max(abs(interpolated - exactValues)./abs(exactValues));
    else
        model.maxInterpolationError = NaN;
    end
end

function value = exactCoefficient(thicknessRatio, cfg, options)
%EXACTCOEFFICIENT One exact three-region evaluation at a given t/R.
    local = cfg;
    local.shellThickness = thicknessRatio*cfg.capsuleOuterRadius;
    local = validate(local);
    state = crackTipStressState(local);
    result = threeRegionShellField(state.deviatoricAmplitude, state.sigmaM, local, ...
        NTheta=options.NTheta, NRadial=options.NRadial);
    value = result.maxPrincipal/state.p;
end
