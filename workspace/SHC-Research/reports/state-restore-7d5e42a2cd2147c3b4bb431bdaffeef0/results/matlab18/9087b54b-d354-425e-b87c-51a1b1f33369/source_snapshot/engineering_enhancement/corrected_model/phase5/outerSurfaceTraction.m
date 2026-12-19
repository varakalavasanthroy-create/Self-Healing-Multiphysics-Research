function traction = outerSurfaceTraction(deviatoric, hydrostatic, options)
%OUTERSURFACETRACTION Traction on the outer capsule surface, resolved in theta.
%   TRACTION = OUTERSURFACETRACTION(DEV, HYD) returns the normal and tangential
%   traction transmitted by the matrix to the capsule outer surface as functions
%   of the polar angle.
%
%   The traction is read directly from the three-region solution:
%       t_n(theta)     = sigma_rr(b, theta)     = C0 + C2*P2(cos theta)
%       t_t(theta)     = sigma_rtheta(b, theta) = C2s*dP2/dtheta
%
%   It is not reassembled from separately scaled amplitudes. The V2.0 module
%   this replaces multiplied and divided by the same quantity before applying a
%   free-standing coefficient, which left a factor of three in the amplitude
%   while every self-consistency check it ran still passed. Reading the field
%   the solver already computed removes that entire class of defect.
    arguments
        deviatoric (1,1) struct
        hydrostatic (1,1) struct
        options.NTheta (1,1) double {mustBePositive} = 721
    end
    theta = linspace(0, pi, options.NTheta);
    field = threeRegionStressField(deviatoric, hydrostatic, ...
        deviatoric.radiusScale, theta, "matrix");

    legendreP2 = (3*cos(theta).^2 - 1)/2;
    legendreDP2 = -3*cos(theta).*sin(theta);

    traction.theta = theta;
    traction.thetaDeg = rad2deg(theta);
    traction.normal = field.sigmaRR(:)';
    traction.shear = field.sigmaRT(:)';
    traction.C0 = hydrostatic.C0;
    traction.C2 = deviatoric.C2;
    traction.C2Shear = deviatoric.C2Shear;
    traction.normalReconstructed = hydrostatic.C0 + deviatoric.C2*legendreP2;
    traction.shearReconstructed = deviatoric.C2Shear*legendreDP2;
    traction.normalResidual = max(abs(traction.normal - traction.normalReconstructed))/ ...
        max(abs(traction.normalReconstructed));
    traction.shearResidual = max(abs(traction.shear - traction.shearReconstructed))/ ...
        max(max(abs(traction.shearReconstructed)), eps);

    [traction.peakNormal, iPeak] = max(traction.normal);
    traction.peakNormalThetaDeg = traction.thetaDeg(iPeak);
    [traction.minNormal, iMin] = min(traction.normal);
    traction.minNormalThetaDeg = traction.thetaDeg(iMin);
    traction.peakShear = max(abs(traction.shear));
    traction.meanNormal = mean(traction.normal.*sin(theta))*pi/2;
    guardRequire(traction.normalResidual < 1e-10, ...
        "outerSurfaceTraction: normal traction does not reconstruct as C0 + C2*P2");
end
