function field = williamsCrackField(KI, r, theta, nu, options)
%WILLIAMSCRACKFIELD Mode-I Williams crack-tip stress and displacement field.
%   FIELD = WILLIAMSCRACKFIELD(KI, R, THETA, NU) evaluates the leading singular
%   term of the Mode-I asymptotic field at polar coordinates (R, THETA) measured
%   from the crack tip, for stress intensity factor KI and Poisson ratio NU.
%
%   FIELD contains sigmaXX, sigmaYY, sigmaXY, sigmaZZ, the hydrostatic stress
%   sigmaM, the deviatoric components SXX, SYY, SZZ, SXY, the three principal
%   stresses and the von Mises equivalent stress. All stresses are in Pa.
%
%   Out-of-plane behaviour
%     plane strain  sigmaZZ = nu*(sigmaXX + sigmaYY)
%     plane stress  sigmaZZ = 0
%
%   On the crack plane ahead of the tip (THETA = 0) the field reduces to
%   sigmaXX = sigmaYY = p, sigmaXY = 0 and, in plane strain, sigmaZZ = 2*nu*p.
%   For nu = 0.35 this gives sigmaM = 0.900*p and the deviator
%   SXX = SYY = +0.100*p, SZZ = -0.200*p. The value SZZ = -0.100*p is an
%   obsolete result and is rejected by the Phase 3 regression test.
    arguments
        KI (1,1) double
        r double {mustBePositive}
        theta double
        nu (1,1) double
        options.Condition (1,1) string {mustBeMember(options.Condition, ...
            ["plane strain", "plane stress"])} = "plane strain"
        options.ShearModulus (1,1) double = NaN
    end
    checkPoisson(nu, "nu");
    [r, theta] = broadcastGrid(r, theta);
    p = KI./sqrt(2*pi*r);
    c1 = cos(theta/2);
    s1 = sin(theta/2);
    c3 = cos(3*theta/2);
    s3 = sin(3*theta/2);

    field.sigmaXX = p.*c1.*(1 - s1.*s3);
    field.sigmaYY = p.*c1.*(1 + s1.*s3);
    field.sigmaXY = p.*c1.*s1.*c3;
    switch options.Condition
        case "plane strain"
            field.sigmaZZ = nu*(field.sigmaXX + field.sigmaYY);
        case "plane stress"
            field.sigmaZZ = zeros(size(field.sigmaXX));
    end
    field.condition = options.Condition;
    field.r = r;
    field.theta = theta;
    field.p = p;

    field.sigmaM = (field.sigmaXX + field.sigmaYY + field.sigmaZZ)/3;
    field.SXX = field.sigmaXX - field.sigmaM;
    field.SYY = field.sigmaYY - field.sigmaM;
    field.SZZ = field.sigmaZZ - field.sigmaM;
    field.SXY = field.sigmaXY;

    [field.principal, field.vonMises] = principalStresses(field.sigmaXX, ...
        field.sigmaYY, field.sigmaZZ, field.sigmaXY);

    if ~isnan(options.ShearModulus)
        kappa = 3 - 4*nu;
        if options.Condition == "plane stress"
            kappa = (3 - nu)/(1 + nu);
        end
        scale = KI/(2*options.ShearModulus).*sqrt(r/(2*pi));
        field.uX = scale.*c1.*(kappa - 1 + 2*s1.^2);
        field.uY = scale.*s1.*(kappa + 1 - 2*c1.^2);
    end
end

function [rOut, thetaOut] = broadcastGrid(r, theta)
%BROADCASTGRID Expand r and theta to a common size.
    if isscalar(r) && ~isscalar(theta)
        rOut = repmat(r, size(theta));
        thetaOut = theta;
    elseif isscalar(theta) && ~isscalar(r)
        rOut = r;
        thetaOut = repmat(theta, size(r));
    else
        guardRequire(isequal(size(r), size(theta)) || (isscalar(r) && isscalar(theta)), ...
            "williamsCrackField: r and theta must be scalar or the same size");
        rOut = r;
        thetaOut = theta;
    end
end
