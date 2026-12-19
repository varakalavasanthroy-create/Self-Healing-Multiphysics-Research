function distances = nearestNeighbour(points, options)
%NEARESTNEIGHBOUR Nearest-neighbour distance for every point in a pattern.
%   DISTANCES = NEARESTNEIGHBOUR(POINTS) returns the distance from each point to
%   its closest neighbour. Pass Periodic=true and EdgeLength to use the
%   minimum-image convention, matching the generator's metric.
    arguments
        points double
        options.Periodic (1,1) logical = false
        options.EdgeLength (1,1) double = NaN
    end
    n = size(points, 1);
    guardRequire(n > 1, "nearestNeighbour: need at least two points");
    if options.Periodic
        guardRequire(~isnan(options.EdgeLength), ...
            "nearestNeighbour: periodic metric needs EdgeLength");
    end
    distances = zeros(n, 1);
    for i = 1:n
        delta = points - points(i, :);
        if options.Periodic
            delta = delta - options.EdgeLength*round(delta/options.EdgeLength);
        end
        norms = vecnorm(delta, 2, 2);
        norms(i) = Inf;
        distances(i) = min(norms);
    end
end
