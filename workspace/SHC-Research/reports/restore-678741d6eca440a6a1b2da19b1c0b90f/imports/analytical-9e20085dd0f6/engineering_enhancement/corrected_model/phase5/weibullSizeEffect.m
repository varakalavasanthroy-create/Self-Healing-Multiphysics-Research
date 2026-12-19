function scaled = weibullSizeEffect(referenceStrength, weibullModulus, volume, referenceVolume)
%WEIBULLSIZEEFFECT Weakest-link scaling of strength with stressed volume.
%   SCALED = WEIBULLSIZEEFFECT(SIGMA0REF, M, V, VREF) applies
%
%       sigma0(V) = sigma0_ref*(Vref/V)^(1/m)
%
%   A larger capsule presents more shell volume, therefore more opportunities
%   for a critical flaw, therefore a lower characteristic strength. The effect
%   is strongest at low m: at m = 1.5 a factor-of-eight volume change moves the
%   characteristic strength by a factor of four, while at m = 8 it moves it by
%   about 25 percent.
    arguments
        referenceStrength (1,1) double {mustBePositive}
        weibullModulus (1,1) double {mustBePositive}
        volume double {mustBePositive}
        referenceVolume (1,1) double {mustBePositive}
    end
    scaled = referenceStrength*(referenceVolume./volume).^(1/weibullModulus);
end
