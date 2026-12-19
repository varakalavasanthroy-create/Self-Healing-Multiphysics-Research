function model = geometry2D(cfg, options)
%GEOMETRY2D Two-dimensional section of the epoxy domain, crack and capsule.
%   MODEL = GEOMETRY2D(CFG) returns polylines for the epoxy boundary, the crack
%   faces and the capsule outline in the plane containing the crack and the
%   capsule centre. Used for figures, for the ANSYS export and as the section
%   on which the plane-strain field is evaluated.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.DomainFactor (1,1) double {mustBePositive} = 12
        options.NPoints (1,1) double {mustBePositive} = 361
    end
    Ro = cfg.capsuleOuterRadius;
    Ri = cfg.capsuleInnerRadius;
    d = cfg.crackTipDistance;
    halfWidth = options.DomainFactor*Ro + d;

    model.domain.x = [-halfWidth, halfWidth, halfWidth, -halfWidth, -halfWidth];
    model.domain.y = [-halfWidth, -halfWidth, halfWidth, halfWidth, -halfWidth];
    model.crackTip = [0, 0];
    model.capsuleCentre = [d, 0];

    theta = linspace(0, 2*pi, options.NPoints);
    model.capsuleOuter.x = d + Ro*cos(theta);
    model.capsuleOuter.y = Ro*sin(theta);
    model.capsuleInner.x = d + Ri*cos(theta);
    model.capsuleInner.y = Ri*sin(theta);

    % Crack occupies x < 0 along y = 0, opening with the LEFM square-root profile.
    xCrack = linspace(-halfWidth, 0, options.NPoints);
    aperture = cfg.crackApertureScale*sqrt(max(-xCrack, 0));
    model.crackUpper.x = xCrack;
    model.crackUpper.y = aperture/2;
    model.crackLower.x = xCrack;
    model.crackLower.y = -aperture/2;

    model.halfWidth = halfWidth;
    model.capsuleDistance = d;
    model.units = "m";
end
