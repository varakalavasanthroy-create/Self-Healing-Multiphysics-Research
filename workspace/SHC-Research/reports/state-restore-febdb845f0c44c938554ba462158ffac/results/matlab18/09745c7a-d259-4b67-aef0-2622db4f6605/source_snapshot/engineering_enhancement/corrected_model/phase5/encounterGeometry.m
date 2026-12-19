function encounter = encounterGeometry(offset, cfg)
%ENCOUNTERGEOMETRY Classify a crack-plane encounter with one capsule.
%   ENCOUNTER = ENCOUNTERGEOMETRY(OFFSET, CFG) describes the encounter between a
%   planar crack and a capsule whose centre lies at perpendicular distance
%   OFFSET from the crack plane.
%
%   The encounter condition is |z - z_crack| < R. Equality is the tangent case:
%   the plane touches at one point, exposes no core and is classified as no
%   encounter.
    arguments
        offset (1,1) double
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    Ro = cfg.capsuleOuterRadius;
    Ri = cfg.capsuleInnerRadius;
    intersection = intersectionGeometry(Ro, offset);
    encounter = intersection;
    encounter.coreBreached = abs(offset) < Ri;
    if encounter.coreBreached
        coreIntersection = intersectionGeometry(Ri, offset);
        encounter.coreChordRadius = coreIntersection.chordRadius;
        encounter.coreExposedArea = coreIntersection.exposedArea;
    else
        encounter.coreChordRadius = 0;
        encounter.coreExposedArea = 0;
    end
    encounter.activationRadius = Ro;
    encounter.note = "A crack that clips only the shell (Ri <= |offset| < Ro) " + ...
        "intersects the capsule but does not open the reservoir.";
end
