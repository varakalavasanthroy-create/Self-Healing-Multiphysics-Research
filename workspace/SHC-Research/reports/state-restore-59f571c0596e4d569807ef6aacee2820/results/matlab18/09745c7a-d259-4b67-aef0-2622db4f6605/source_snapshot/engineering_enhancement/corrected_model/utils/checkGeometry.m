function [outerRadius, thickness] = checkGeometry(outerRadius, thickness)
%CHECKGEOMETRY Validate capsule outer radius and shell thickness.
%   [RO, T] = CHECKGEOMETRY(RO, T) requires RO > 0, T > 0 and T < RO, so the
%   shell can never be thicker than the capsule it encloses.
    arguments
        outerRadius (1,1) double
        thickness (1,1) double
    end
    guardRequire(outerRadius > 0, "capsule outer radius must be > 0");
    guardRequire(thickness > 0, "shell thickness must be > 0");
    guardRequire(thickness < outerRadius, ...
        sprintf("shell thickness %.3e >= outer radius %.3e", thickness, outerRadius));
end
