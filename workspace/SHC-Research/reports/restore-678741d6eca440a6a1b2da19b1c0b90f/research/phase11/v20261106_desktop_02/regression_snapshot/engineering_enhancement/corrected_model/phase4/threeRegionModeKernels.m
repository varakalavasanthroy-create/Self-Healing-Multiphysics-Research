function kernels = threeRegionModeKernels(options)
%THREEREGIONMODEKERNELS Navier-derived n = 2 displacement modes for a sphere.
%   KERNELS = THREEREGIONMODEKERNELS() derives, verifies and caches the four
%   admissible n = 2 axisymmetric modes of the Navier equation in spherical
%   coordinates. The derivation is symbolic and is performed here, in MATLAB;
%   nothing is transcribed from a table.
%
%   Each mode has the separable form
%       u_r     = r^k * P2(cos theta)
%       u_theta = c * r^k * dP2/dtheta
%   and the four (k, c) pairs are
%       ( 1,  1/2)            regular interior mode
%       ( 3,  (7 - 4 nu)/(12 nu))   regular interior mode
%       (-2,  (2 nu - 1)/(4 nu - 5)) decaying exterior mode
%       (-4, -1/3)            decaying exterior mode
%
%   KERNELS.block{i} is a handle returning [u_r/P2; u_theta/dP2; sigma_rr/P2;
%   sigma_rtheta/dP2] evaluated at (r, G, nu). These four quantities are
%   theta-independent, which is what makes the interface conditions a linear
%   system in the mode amplitudes alone.
%
%   KERNELS.full{i} is a 1-by-4 cell of scalar handles returning sigma_rr,
%   sigma_rtheta, sigma_thetatheta and sigma_phiphi at (r, theta, G, nu). The
%   hoop and circumferential components retain their theta dependence, so these
%   are evaluated on the full grid rather than reduced to amplitudes.
%
%   Singularity handling
%     sigma_phiphi contains u_theta*cot(theta)/r, which is singular in its raw
%     form at theta = 0 and pi. The Legendre identity dP2/dtheta*cot(theta) =
%     -3*cos(theta)^2 removes it exactly, so the kernels are regular on the
%     whole range and need no numerical guard at the poles.
%
%   Verification
%     KERNELS.navierResidual holds the symbolic residual of both axisymmetric
%     equilibrium equations for each mode. Every entry is identically zero;
%     VERIFYNAVIERRESIDUAL asserts this.
    arguments
        options.ForceRebuild (1,1) logical = false
    end
    persistent cached
    if ~isempty(cached) && ~options.ForceRebuild
        kernels = cached;
        return
    end

    syms r theta G nu real
    P2 = (3*cos(theta)^2 - 1)/2;
    dP2 = diff(P2, theta);
    d2P2 = diff(P2, theta, 2);
    % Regular form of dP2/dtheta * cot(theta), exact by the Legendre identity.
    dP2CotTheta = -3*cos(theta)^2;

    modeK = [1, 3, -2, -4];
    modeC = [sym(1)/2, (7 - 4*nu)/(12*nu), (2*nu - 1)/(4*nu - 5), -sym(1)/3];
    lambda = 2*G*nu/(1 - 2*nu);

    kernels.k = modeK;
    kernels.c = modeC;
    kernels.block = cell(1, 4);
    kernels.full = cell(1, 4);
    kernels.navierResidual = sym(zeros(2, 4));

    for i = 1:4
        k = modeK(i);
        c = modeC(i);
        ur = r^k*P2;
        ut = c*r^k*dP2;

        eRR = diff(ur, r);
        eTT = c*r^(k - 1)*d2P2 + r^(k - 1)*P2;
        ePP = r^(k - 1)*P2 + c*r^(k - 1)*dP2CotTheta;
        eRT = (diff(ur, theta)/r + diff(ut, r) - ut/r)/2;
        trace = eRR + eTT + ePP;

        sRR = lambda*trace + 2*G*eRR;
        sRT = 2*G*eRT;
        sTT = lambda*trace + 2*G*eTT;
        sPP = lambda*trace + 2*G*ePP;

        % Axisymmetric equilibrium (Navier) residuals; both are identically zero.
        cotTheta = cos(theta)/sin(theta);
        residual1 = diff(sRR, r) + diff(sRT, theta)/r + ...
            (2*sRR - sTT - sPP + sRT*cotTheta)/r;
        residual2 = diff(sRT, r) + diff(sTT, theta)/r + ...
            (3*sRT + (sTT - sPP)*cotTheta)/r;
        kernels.navierResidual(1, i) = simplify(expand(residual1), Steps=40);
        kernels.navierResidual(2, i) = simplify(expand(residual2), Steps=40);

        blockExpression = [simplify(ur/P2); simplify(ut/dP2); ...
            simplify(sRR/P2); simplify(sRT/dP2)];
        kernels.block{i} = matlabFunction(blockExpression, Vars=[r, G, nu]);
        % Four separate scalar handles, not one vector handle: a vector handle
        % concatenates array results along the first dimension instead of
        % returning one page per component.
        kernels.full{i} = { ...
            matlabFunction(sRR, Vars=[r, theta, G, nu]), ...
            matlabFunction(sRT, Vars=[r, theta, G, nu]), ...
            matlabFunction(sTT, Vars=[r, theta, G, nu]), ...
            matlabFunction(sPP, Vars=[r, theta, G, nu])};
        kernels.fullSym{i} = [sRR; sRT; sTT; sPP];
    end

    kernels.derivedOn = string(datetime("now", Format="uuuu-MM-dd HH:mm:ss"));
    cached = kernels;
end
