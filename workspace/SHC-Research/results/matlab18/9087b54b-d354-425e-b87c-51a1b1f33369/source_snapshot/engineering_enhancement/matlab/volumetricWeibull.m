function result = volumetricWeibull(sigmaTensile, dV, sigma0, m, V0)
%VOLUMETRICWEIBULL Nonuniform tensile-stress weakest-link volume hazard.
% sigmaTensile: Pa, one consistently selected tensile criterion per integration
% point; dV: m^3 integration weights. sigma0 is calibrated at reference V0.
% Do not ALSO apply a reference-volume strength scaling before this function.
    assert(isnumeric(sigmaTensile)&&isreal(sigmaTensile)&& ...
        all(isfinite(sigmaTensile(:))),'Enhancement:Inputs','Invalid stress.');
    assert(isequal(size(sigmaTensile),size(dV))&&isreal(dV)&& ...
        all(isfinite(dV(:)))&&all(dV(:)>=0)&&sum(dV(:))>0, ...
        'Enhancement:Inputs','Stress and positive-volume weights must match.');
    v=[sigma0,m,V0];
    assert(isreal(v)&&numel(v)==3&&all(isfinite(v))&&all(v>0), ...
        'Enhancement:Inputs','Positive finite sigma0, m, V0 required.');
    terms=(max(sigmaTensile,0)/sigma0).^m.*(dV/V0);
    result.hazard=sum(terms(:));
    result.probability=-expm1(-result.hazard);
    result.integratedVolume=sum(dV(:));
    result.referenceVolume=V0;
    result.label='CONDITIONAL ON CALIBRATED WEIBULL PARAMETERS AND CHOSEN STRESS CRITERION';
end
