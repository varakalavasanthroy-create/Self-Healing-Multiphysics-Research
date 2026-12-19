function result = threeRegionShellField(deviatoricAmplitude, meanStress, cfg, options)
%THREEREGIONSHELLFIELD Peak PMMA shell stress from the exact three-region solution.
%   RESULT = THREEREGIONSHELLFIELD(S, SIGMAM, CFG) regenerates the shell stress
%   field directly from the three-region solution and locates the maximum
%   principal tensile stress together with its radial and angular position.
%
%   The shell stress is never obtained by applying a Lame thick-sphere formula
%   to a previously computed interface pressure. That route was the source of
%   the obsolete 67.90 MPa and 80.65 MPa values and is not used anywhere here.
    arguments
        deviatoricAmplitude (1,1) double
        meanStress (1,1) double
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.NTheta (1,1) double {mustBePositive} = cfg.nTheta
        options.NRadial (1,1) double {mustBePositive} = cfg.nRadial
        options.Core (1,1) string {mustBeMember(options.Core, ["liquid", "elastic"])} = "liquid"
    end
    deviatoric = solveThreeRegionDeviatoric(deviatoricAmplitude, cfg, Core=options.Core);
    hydrostatic = solveThreeRegionHydrostatic(meanStress, cfg);

    radius = linspace(cfg.capsuleInnerRadius, cfg.capsuleOuterRadius, options.NRadial);
    theta = linspace(0, pi, options.NTheta);
    field = threeRegionStressField(deviatoric, hydrostatic, radius, theta, "shell");

    [peakValue, linearIndex] = max(field.maxPrincipal(:));
    [iRadius, iTheta] = ind2sub(size(field.maxPrincipal), linearIndex);

    result.maxPrincipal = peakValue;
    result.peakRadius = radius(iRadius);
    result.peakRadiusOverOuter = radius(iRadius)/cfg.capsuleOuterRadius;
    result.peakThetaDeg = rad2deg(theta(iTheta));
    result.sigmaRRAtPeak = field.sigmaRR(iRadius, iTheta);
    result.sigmaRTAtPeak = field.sigmaRT(iRadius, iTheta);
    result.sigmaTTAtPeak = field.sigmaTT(iRadius, iTheta);
    result.sigmaPPAtPeak = field.sigmaPP(iRadius, iTheta);
    result.vonMisesAtPeak = field.vonMises(iRadius, iTheta);
    result.C0 = hydrostatic.C0;
    result.C2 = deviatoric.C2;
    result.C2Shear = deviatoric.C2Shear;
    result.corePressure = hydrostatic.coreP;
    result.deviatoric = deviatoric;
    result.hydrostatic = hydrostatic;
    result.field = field;
    result.radius = radius;
    result.theta = theta;
    result.maxResidual = max(deviatoric.maxResidual, hydrostatic.maxResidual);
    result.gridNTheta = options.NTheta;
    result.gridNRadial = options.NRadial;
end
