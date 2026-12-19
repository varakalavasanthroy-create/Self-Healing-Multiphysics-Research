function probability = weibullFailure(stress, characteristicStrength, weibullModulus)
%WEIBULLFAILURE Two-parameter Weibull failure probability.
%   P = WEIBULLFAILURE(SIGMA, SIGMA0, M) returns
%
%       P_f = 1 - exp(-(sigma/sigma0)^m)
%
%   Compressive stress carries no failure probability for a brittle shell, so
%   the stress is clamped at zero from below.
    arguments
        stress double
        characteristicStrength (1,1) double {mustBePositive}
        weibullModulus (1,1) double {mustBePositive}
    end
    tensile = max(stress, 0);
    probability = checkProbability(-expm1(-(tensile/characteristicStrength).^weibullModulus));
end
