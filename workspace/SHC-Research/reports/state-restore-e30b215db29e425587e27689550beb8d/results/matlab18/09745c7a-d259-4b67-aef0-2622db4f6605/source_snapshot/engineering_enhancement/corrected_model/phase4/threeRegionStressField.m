function field = threeRegionStressField(deviatoric, hydrostatic, radius, theta, region)
%THREEREGIONSTRESSFIELD Full stress field from a three-region solution.
%   FIELD = THREEREGIONSTRESSFIELD(DEV, HYD, R, THETA, REGION) superposes the
%   deviatoric n = 2 solution and the spherically symmetric n = 0 solution and
%   returns the complete stress state on the (R, THETA) grid. REGION is "shell"
%   or "matrix".
%
%   FIELD contains sigmaRR, sigmaRT, sigmaTT, sigmaPP, the three principal
%   stresses, the maximum principal stress and the von Mises equivalent stress.
%   Because sigma_rphi and sigma_thetaphi vanish for an axisymmetric field,
%   sigma_phiphi is itself a principal stress and the remaining two follow from
%   the in-plane (r, theta) eigenvalue problem in closed form.
    arguments
        deviatoric (1,1) struct
        hydrostatic (1,1) struct
        radius double
        theta double
        region (1,1) string {mustBeMember(region, ["shell", "matrix"])}
    end
    kernels = threeRegionModeKernels();
    b = deviatoric.radiusScale;
    switch region
        case "shell"
            amplitudes = deviatoric.shellNormalised;
            G = deviatoric.shellShear;
            nu = deviatoric.shellNu;
            K = hydrostatic.shellBulk;
            Gh = hydrostatic.shellShear;
            constantA = hydrostatic.shellA;
            constantB = hydrostatic.shellB;
        case "matrix"
            amplitudes = deviatoric.matrixNormalised;
            G = deviatoric.matrixShear;
            nu = deviatoric.matrixNu;
            K = hydrostatic.matrixBulk;
            Gh = hydrostatic.matrixShear;
            constantA = hydrostatic.matrixC;
            constantB = hydrostatic.matrixD;
    end

    [radiusGrid, thetaGrid] = ndgrid(radius(:), theta(:));
    rho = radiusGrid/b;
    sigmaRR = zeros(size(rho));
    sigmaRT = zeros(size(rho));
    sigmaTT = zeros(size(rho));
    sigmaPP = zeros(size(rho));
    for i = 1:4
        if amplitudes(i) == 0
            continue
        end
        scale = amplitudes(i)/b;
        handles = kernels.full{i};
        sigmaRR = sigmaRR + scale*expandToGrid(handles{1}(rho, thetaGrid, G, nu), rho);
        sigmaRT = sigmaRT + scale*expandToGrid(handles{2}(rho, thetaGrid, G, nu), rho);
        sigmaTT = sigmaTT + scale*expandToGrid(handles{3}(rho, thetaGrid, G, nu), rho);
        sigmaPP = sigmaPP + scale*expandToGrid(handles{4}(rho, thetaGrid, G, nu), rho);
    end

    radialHydrostatic = 3*K*constantA - 4*Gh*constantB./radiusGrid.^3;
    hoopHydrostatic = 3*K*constantA + 2*Gh*constantB./radiusGrid.^3;
    field.sigmaRR = sigmaRR + radialHydrostatic;
    field.sigmaRT = sigmaRT;
    field.sigmaTT = sigmaTT + hoopHydrostatic;
    field.sigmaPP = sigmaPP + hoopHydrostatic;

    meanInPlane = (field.sigmaRR + field.sigmaTT)/2;
    radiusMohr = sqrt(((field.sigmaRR - field.sigmaTT)/2).^2 + field.sigmaRT.^2);
    field.principal1 = meanInPlane + radiusMohr;
    field.principal2 = meanInPlane - radiusMohr;
    field.principal3 = field.sigmaPP;
    field.maxPrincipal = max(field.principal1, field.principal3);
    field.minPrincipal = min(field.principal2, field.principal3);
    field.vonMises = sqrt(0.5*((field.principal1 - field.principal2).^2 + ...
        (field.principal2 - field.principal3).^2 + (field.principal3 - field.principal1).^2));
    field.hydrostatic = (field.sigmaRR + field.sigmaTT + field.sigmaPP)/3;
    field.radius = radiusGrid;
    field.theta = thetaGrid;
    field.region = region;
end

function expanded = expandToGrid(value, reference)
%EXPANDTOGRID Broadcast a possibly scalar kernel result to the evaluation grid.
%   A generated kernel whose expression does not depend on r or theta returns a
%   scalar. Broadcasting here keeps the superposition loop shape-correct without
%   special-casing each mode.
    if isscalar(value)
        expanded = value*ones(size(reference));
    else
        expanded = value;
    end
end
