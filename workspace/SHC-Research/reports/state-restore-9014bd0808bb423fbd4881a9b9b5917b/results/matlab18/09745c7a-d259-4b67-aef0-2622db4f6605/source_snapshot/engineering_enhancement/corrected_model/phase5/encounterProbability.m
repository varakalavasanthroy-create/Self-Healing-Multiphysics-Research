function result = encounterProbability(numberDensity, activationRadius, options)
%ENCOUNTERPROBABILITY Expected activated capsules per unit crack area.
%   RESULT = ENCOUNTERPROBABILITY(NV, RA) returns the exact expectation for a
%   planar crack cutting a Poisson field of capsules: the capsules activated are
%   exactly those whose centre lies within +/- RA of the crack plane, so
%
%       N/A = 2*RA*NV
%
%   This is an exact geometric result and is used to validate the Monte Carlo
%   estimator, not the other way round.
%
%   RESULT = ENCOUNTERPROBABILITY(NV, RA, Points=P, EdgeLength=L) additionally
%   returns the Monte Carlo estimate from an explicit point pattern, which is
%   the quantity that differs for a hard-core (non-Poisson) pattern.
    arguments
        numberDensity (1,1) double {mustBePositive}
        activationRadius (1,1) double {mustBePositive}
        options.Points double = []
        options.EdgeLength (1,1) double = NaN
        options.PlaneZ (1,1) double = NaN
    end
    result.numberDensity = numberDensity;
    result.activationRadius = activationRadius;
    result.analytic = 2*activationRadius*numberDensity;
    result.equation = "N/A = 2*r_activation*n_volume";

    if ~isempty(options.Points)
        guardRequire(~isnan(options.EdgeLength), ...
            "encounterProbability: Monte Carlo estimate needs EdgeLength");
        planeZ = options.PlaneZ;
        if isnan(planeZ)
            planeZ = options.EdgeLength/2;
        end
        hit = abs(options.Points(:, 3) - planeZ) <= activationRadius;
        result.monteCarlo = sum(hit)/options.EdgeLength^2;
        result.hitMask = hit;
        result.hitCount = sum(hit);
        result.relativeError = abs(result.monteCarlo - result.analytic)/result.analytic;
        % Fraction of ALL capsules that the crack plane activates.
        result.activatedFraction = sum(hit)/size(options.Points, 1);
    else
        result.monteCarlo = NaN;
        result.relativeError = NaN;
        result.activatedFraction = NaN;
    end
end
