function [r, g] = pairCorrelation(points, edgeLength, options)
%PAIRCORRELATION Radial distribution function g(r) of a point pattern in a cube.
%   [R, G] = PAIRCORRELATION(POINTS, L) estimates g(r) under the minimum-image
%   convention, which removes the edge bias that otherwise drives g(r) below one
%   for a Poisson pattern. Without periodic correction an unbiased estimate
%   requires RMAX much smaller than L/4.
%
%   A Poisson pattern gives g(r) approximately one at all separations; a
%   hard-core pattern gives g(r) exactly zero inside the exclusion distance.
    arguments
        points double
        edgeLength (1,1) double {mustBePositive}
        options.RMax (1,1) double {mustBePositive} = edgeLength/4
        options.NBins (1,1) double {mustBePositive} = 25
        options.Periodic (1,1) logical = true
    end
    n = size(points, 1);
    guardRequire(n > 1, "pairCorrelation: need at least two points");
    distances = pairDistances(points, edgeLength, options.Periodic);
    edges = linspace(0, options.RMax, options.NBins + 1);
    counts = histcounts(distances, edges);
    r = 0.5*(edges(2:end) + edges(1:end - 1));
    shellVolume = 4/3*pi*(edges(2:end).^3 - edges(1:end - 1).^3);
    density = n/edgeLength^3;
    expected = 0.5*n*density*shellVolume;
    g = zeros(size(r));
    valid = expected > 0;
    g(valid) = counts(valid)./expected(valid);
end

function distances = pairDistances(points, edgeLength, periodic)
%PAIRDISTANCES All unordered pair distances, optionally minimum-image.
    n = size(points, 1);
    distances = zeros(n*(n - 1)/2, 1);
    cursor = 0;
    for i = 1:n - 1
        delta = points(i + 1:end, :) - points(i, :);
        if periodic
            delta = delta - edgeLength*round(delta/edgeLength);
        end
        block = vecnorm(delta, 2, 2);
        distances(cursor + 1:cursor + numel(block)) = block;
        cursor = cursor + numel(block);
    end
end
