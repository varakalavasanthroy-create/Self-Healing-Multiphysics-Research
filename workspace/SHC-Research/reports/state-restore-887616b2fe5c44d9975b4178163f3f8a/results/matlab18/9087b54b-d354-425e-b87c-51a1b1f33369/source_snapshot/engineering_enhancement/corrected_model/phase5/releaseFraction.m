function fraction = releaseFraction(crackAperture, capsuleDiameter, options)
%RELEASEFRACTION Fraction of the reservoir evacuated after shell rupture.
%   FRACTION = RELEASEFRACTION(W, D) returns the evacuated fraction
%
%       eta = etaMax*(1 - exp(-SHAPE*w/(D/2)))
%
%   Rupture is not instantaneous complete evacuation. A shell that cracks while
%   the crack faces are barely separated releases only a small part of its
%   contents; the evacuated fraction rises as the faces open. The shape constant
%   is a DECLARED SENSITIVITY PARAMETER (assumption A-09), not a measured
%   quantity, and is swept in the Phase 10 uncertainty analysis.
    arguments
        crackAperture double
        capsuleDiameter double {mustBePositive}
        options.Shape (1,1) double {mustBePositive} = 3.0
        options.MaxFraction (1,1) double {mustBePositive} = 1.0
    end
    normalised = max(crackAperture, 0)./(0.5*capsuleDiameter);
    guardRequire(options.MaxFraction <= 1, "releaseFraction: MaxFraction must not exceed one");
    fraction = checkProbability(options.MaxFraction*(-expm1(-options.Shape*normalised)));
end
