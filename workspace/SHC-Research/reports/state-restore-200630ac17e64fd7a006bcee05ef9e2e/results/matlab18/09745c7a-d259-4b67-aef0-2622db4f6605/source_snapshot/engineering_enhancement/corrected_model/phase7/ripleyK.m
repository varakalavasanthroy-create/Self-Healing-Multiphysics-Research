function K = ripleyK(points, edgeLength, radii, options)
%RIPLEYK Ripley K function of a point pattern in a cube.
%   K = RIPLEYK(POINTS, L, RADII) returns the expected number of further points
%   within each radius, divided by the intensity. For a Poisson pattern in three
%   dimensions K(r) = 4/3*pi*r^3, which is the reference curve for detecting
%   clustering (K above) or regularity (K below).
    arguments
        points double
        edgeLength (1,1) double {mustBePositive}
        radii (1,:) double
        options.Periodic (1,1) logical = true
    end
    n = size(points, 1);
    density = n/edgeLength^3;
    K = zeros(size(radii));
    for j = 1:numel(radii)
        count = 0;
        for i = 1:n
            delta = points - points(i, :);
            if options.Periodic
                delta = delta - edgeLength*round(delta/edgeLength);
            end
            norms = vecnorm(delta, 2, 2);
            count = count + sum(norms <= radii(j)) - 1;
        end
        K(j) = count/(n*density);
    end
end
