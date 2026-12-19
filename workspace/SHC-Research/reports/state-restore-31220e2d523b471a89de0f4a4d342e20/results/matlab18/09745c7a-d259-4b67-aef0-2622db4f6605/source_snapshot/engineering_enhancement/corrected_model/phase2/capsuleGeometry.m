function geometry = capsuleGeometry(diameter, thickness)
%CAPSULEGEOMETRY Concentric spherical capsule geometry and derived volumes.
%   GEOMETRY = CAPSULEGEOMETRY(DIAMETER, THICKNESS) returns outer radius, inner
%   core radius, shell thickness, core volume, shell volume, total volume, the
%   core volume fraction and the shell surface area used for the Weibull size
%   effect. Assumes a perfect concentric sphere (assumption A-01).
    arguments
        diameter (1,1) double {mustBePositive}
        thickness (1,1) double {mustBePositive}
    end
    outerRadius = diameter/2;
    checkGeometry(outerRadius, thickness);
    geometry.diameter = diameter;
    geometry.outerRadius = outerRadius;
    geometry.innerRadius = outerRadius - thickness;
    geometry.thickness = thickness;
    geometry.thicknessRatio = thickness/outerRadius;
    geometry.coreVolume = 4/3*pi*geometry.innerRadius^3;
    geometry.shellVolume = 4/3*pi*(outerRadius^3 - geometry.innerRadius^3);
    geometry.totalVolume = 4/3*pi*outerRadius^3;
    geometry.coreFraction = geometry.coreVolume/geometry.totalVolume;
    geometry.outerArea = 4*pi*outerRadius^2;
    % Uniform-stress Weibull equivalent uses the exact shell volume.
    geometry.weibullVolume = geometry.shellVolume; % exact spherical shell volume
    geometry.isThinShell = geometry.thicknessRatio < 0.2;
end
