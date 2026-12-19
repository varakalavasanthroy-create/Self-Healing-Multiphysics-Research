function intersection = intersectionGeometry(outerRadius, offset)
%INTERSECTIONGEOMETRY Geometry of a plane crack cutting a spherical capsule.
%   INTERSECTION = INTERSECTIONGEOMETRY(RO, OFFSET) describes the intersection
%   of a plane at perpendicular distance OFFSET from the capsule centre with a
%   sphere of radius RO.
%
%   The encounter condition is |z - z_crack| < R. OFFSET exactly equal to RO is
%   the tangent case: the plane touches at a single point, the chord radius is
%   zero and the capsule is classified as NOT intersected, because a tangent
%   plane exposes no core.
    arguments
        outerRadius (1,1) double {mustBePositive}
        offset (1,1) double
    end
    d = abs(offset);
    intersection.offset = offset;
    intersection.normalisedOffset = d/outerRadius;
    intersection.intersects = d < outerRadius;
    if intersection.intersects
        intersection.chordRadius = sqrt(outerRadius^2 - d^2);
    else
        intersection.chordRadius = 0;
    end
    intersection.chordDiameter = 2*intersection.chordRadius;
    intersection.exposedArea = pi*intersection.chordRadius^2;
    % Spherical cap on the far side of the plane, height Ro - d.
    capHeight = max(outerRadius - d, 0);
    intersection.capHeight = capHeight;
    intersection.capVolume = pi*capHeight^2*(3*outerRadius - capHeight)/3;
    if d == 0
        intersection.classification = "CENTRED";
    elseif d < outerRadius
        intersection.classification = "PARTIAL";
    elseif abs(d - outerRadius) <= eps(outerRadius)*4
        intersection.classification = "TANGENT";
    else
        intersection.classification = "NO INTERSECTION";
    end
end
