function coverage = healingCoverage(deliveredVolume, crackLength, meanAperture, depth)
%HEALINGCOVERAGE Volume-filling coverage of a crack by delivered healing agent.
%   COVERAGE = HEALINGCOVERAGE(V, L, W, DEPTH) returns the filled fraction of
%   the crack volume and the equivalent healed length.
%
%   Delivered volume is not healed volume. This quantity is an UPPER BOUND: it
%   assumes every delivered unit wets the faces and cures in place. Cure
%   conversion is BLOCKED for this system because no kinetics evidence exists,
%   so the filled fraction can never be reported as a healing efficiency.
    arguments
        deliveredVolume double {mustBeNonnegative}
        crackLength (1,1) double {mustBeNonnegative}
        meanAperture (1,1) double {mustBeNonnegative}
        depth (1,1) double {mustBePositive} = 1
    end
    crackVolume = crackLength*meanAperture*depth;
    coverage.deliveredVolume = deliveredVolume;
    coverage.crackVolume = crackVolume;
    if crackVolume <= 0
        coverage.fraction = 0;
    else
        coverage.fraction = min(1, deliveredVolume/crackVolume);
    end
    coverage.healedLength = coverage.fraction*crackLength;
    coverage.label = "CONDITIONAL - UPPER BOUND";
    coverage.note = "Volume-filling upper bound. Every delivered unit is assumed to " + ...
        "wet and cure in place. Cure conversion is BLOCKED (no kinetics evidence), " + ...
        "so filled is not healed and this is not a healing efficiency.";
end
