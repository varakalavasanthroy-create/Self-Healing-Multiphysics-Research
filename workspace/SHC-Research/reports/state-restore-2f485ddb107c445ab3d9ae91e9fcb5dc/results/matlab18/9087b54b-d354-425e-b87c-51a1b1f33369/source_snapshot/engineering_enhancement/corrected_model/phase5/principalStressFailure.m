function verdict = principalStressFailure(maxPrincipalStress, strength)
%PRINCIPALSTRESSFAILURE Deterministic brittle failure by maximum principal stress.
%   VERDICT = PRINCIPALSTRESSFAILURE(SIGMA1, STRENGTH) applies the maximum
%   principal tensile stress criterion, which is the correct criterion for a
%   brittle glassy polymer shell.
%
%   Von Mises is NOT used as the primary rupture decision. It is a yield
%   criterion for ductile metals, is insensitive to hydrostatic stress and to
%   the sign of the deviator, and would predict failure under compression where
%   a brittle shell survives. Von Mises is reported elsewhere as a diagnostic.
    arguments
        maxPrincipalStress double
        strength (1,1) double {mustBePositive}
    end
    tensile = max(maxPrincipalStress, 0);
    verdict.criterion = "maximum principal tensile stress";
    verdict.maxPrincipalStress = maxPrincipalStress;
    verdict.strength = strength;
    verdict.utilisation = tensile/strength;
    verdict.fails = tensile >= strength;
    verdict.margin = strength - tensile;
    verdict.note = "von Mises is not used as the primary rupture decision for a brittle shell";
end
