function [centres, report] = rsaHardCore(targetCount, edgeLength, exclusionDistance, options)
%RSAHARDCORE Random sequential adsorption hard-core point process in a cube.
%   [CENTRES, REPORT] = RSAHARDCORE(N, L, DMIN) places up to N points in a cube
%   of edge L such that no two are closer than DMIN.
%
%   Periodic boundaries are used by default. This matters: the exclusion rule
%   and the pair-correlation estimator must measure distance with the same
%   metric. Generating under free boundaries and estimating g(r) under the
%   minimum-image convention silently biases the result.
    arguments
        targetCount (1,1) double {mustBePositive}
        edgeLength (1,1) double {mustBePositive}
        exclusionDistance (1,1) double {mustBeNonnegative}
        options.MaxAttempts (1,1) double {mustBePositive} = 2e5
        options.Periodic (1,1) logical = true
        options.Generator = RandStream("threefry", Seed=1)
    end
    targetCount = round(targetCount);
    centres = zeros(targetCount, 3);
    placed = 0;
    attempts = 0;
    while placed < targetCount && attempts < options.MaxAttempts
        candidate = rand(options.Generator, 1, 3)*edgeLength;
        attempts = attempts + 1;
        if placed > 0 && exclusionDistance > 0
            delta = centres(1:placed, :) - candidate;
            if options.Periodic
                delta = delta - edgeLength*round(delta/edgeLength);
            end
            if min(vecnorm(delta, 2, 2)) < exclusionDistance
                continue
            end
        end
        placed = placed + 1;
        centres(placed, :) = candidate;
    end
    centres = centres(1:placed, :);
    report.requested = targetCount;
    report.placed = placed;
    report.attempts = attempts;
    report.acceptanceRatio = placed/max(attempts, 1);
    report.saturated = placed < targetCount;
    report.exclusionDistance = exclusionDistance;
    report.periodic = options.Periodic;
end
