function state = crackTipStressState(cfg, options)
%CRACKTIPSTRESSSTATE Remote stress state delivered to the capsule location.
%   STATE = CRACKTIPSTRESSSTATE(CFG) evaluates the Mode-I field on the crack
%   plane ahead of the tip at the capsule standoff distance and decomposes it
%   into the hydrostatic part and the axisymmetric deviatoric amplitude that
%   drive the three-region elasticity solution.
%
%   On the crack plane the state is sigmaXX = sigmaYY = p and, in plane strain,
%   sigmaZZ = 2*nu*p. Therefore
%       sigmaM = (2 + 2*nu)/3 * p
%       SZZ    = (4*nu - 2)/3 * p
%   SZZ is the amplitude passed to the deviatoric three-region problem, because
%   the n = 2 spherical harmonic of an axisymmetric deviator is set by its
%   out-of-plane component.
%
%   STATE = CRACKTIPSTRESSSTATE(CFG, Loading="remote") instead builds the
%   uniaxial remote-tension state sigmaYY = sigmaInfinity, for which
%   sigmaM = sigmaInfinity/3 and SZZ = -sigmaInfinity/3, with the axis of
%   symmetry along the loading direction so the deviatoric amplitude passed on
%   is 2*sigmaInfinity/3.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Loading (1,1) string {mustBeMember(options.Loading, ...
            ["crack tip", "remote"])} = "crack tip"
        options.DistanceOverD (1,1) double {mustBePositive} = cfg.capsuleDistanceOverD
    end
    nu = cfg.matrixNu;
    checkPoisson(nu, "matrixNu");
    state.loading = options.Loading;
    state.nu = nu;

    switch options.Loading
        case "crack tip"
            distance = options.DistanceOverD*cfg.capsuleDiameter;
            KI = cfg.stressIntensity;
            p = KI/sqrt(2*pi*distance);
            state.KI = KI;
            state.distance = distance;
            state.distanceOverD = options.DistanceOverD;
            state.p = p;
            state.sigmaXX = p;
            state.sigmaYY = p;
            state.sigmaZZ = 2*nu*p;
            state.sigmaXY = 0;
            state.sigmaM = (2 + 2*nu)/3*p;
            state.deviatoricAmplitude = (4*nu - 2)/3*p;
            state.symmetryAxis = "z (crack front direction)";
        case "remote"
            sigmaInfinity = cfg.remoteStress;
            state.KI = NaN;
            state.distance = Inf;
            state.distanceOverD = Inf;
            state.p = sigmaInfinity;
            state.sigmaXX = 0;
            state.sigmaYY = sigmaInfinity;
            state.sigmaZZ = 0;
            state.sigmaXY = 0;
            state.sigmaM = sigmaInfinity/3;
            % Deviator along the tensile axis: S_yy = 2/3 * sigma_infinity.
            state.deviatoricAmplitude = 2/3*sigmaInfinity;
            state.symmetryAxis = "y (tensile axis)";
    end

    state.SXX = state.sigmaXX - state.sigmaM;
    state.SYY = state.sigmaYY - state.sigmaM;
    state.SZZ = state.sigmaZZ - state.sigmaM;
    [state.principal, state.vonMises] = principalStresses(state.sigmaXX, ...
        state.sigmaYY, state.sigmaZZ, state.sigmaXY);
    state.maxPrincipal = state.principal(1);
    state.triaxiality = state.sigmaM/max(state.vonMises, eps);
end
