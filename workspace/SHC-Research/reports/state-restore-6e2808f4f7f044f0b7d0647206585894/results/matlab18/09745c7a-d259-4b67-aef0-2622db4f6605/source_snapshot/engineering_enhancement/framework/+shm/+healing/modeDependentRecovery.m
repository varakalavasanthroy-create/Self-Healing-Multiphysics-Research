function out=modeDependentRecovery(network,bondedFraction,adhesionEfficiency,p)
%MODEDEPENDENTRECOVERY Explicit area/energy hypothesis for I,II,III recovery.
% Gc values J/m^2; Eprime and shear moduli Pa. Inputs require calibration.
% network is an independent network variable, not volume filling. No clipping
% of recovery ratios: healed resistance may exceed the declared virgin value.
    required={'networkBond','exponent','residualGc','fullyCuredIncrementGc','virginGc', ...
        'virginEprime','healedEprime','virginShearModulus','healedShearModulus','calibrationStatus'};
    assert(isstruct(p)&&all(isfield(p,required)),'shm:RecoveryInput','Missing recovery parameters.');
    assert(isscalar(p.networkBond)&&p.networkBond>=0&&p.networkBond<1, ...
        'shm:RecoveryInput','Invalid networkBond.');
    for name={'exponent','residualGc','fullyCuredIncrementGc','virginGc'}
        v=p.(name{1});
        assert(isreal(v)&&isequal(size(v),[1,3])&&all(isfinite(v))&&all(v>=0), ...
            'shm:RecoveryInput','Mode properties must be finite nonnegative 1x3.');
    end
    assert(all(p.exponent>0)&&all(p.virginGc>0),'shm:RecoveryInput','Positive exponents/virgin energies required.');
    for name={'virginEprime','healedEprime','virginShearModulus','healedShearModulus'}
        validateattributes(p.(name{1}),{'double'},{'real','scalar','finite','positive'});
    end
    assert(isreal(network)&&all(isfinite(network(:)))&&all(network(:)>=0)&&all(network(:)<=1)&& ...
        isscalar(bondedFraction)&&isfinite(bondedFraction)&&bondedFraction>=0&&bondedFraction<=1&& ...
        isscalar(adhesionEfficiency)&&isfinite(adhesionEfficiency)&&adhesionEfficiency>=0&&adhesionEfficiency<=1, ...
        'shm:RecoveryInput','Network and area/adhesion bounds invalid.');
    progress=max(network(:)-p.networkBond,0)/(1-p.networkBond);
    out.maturity=progress.^p.exponent;
    out.Gc=p.residualGc+bondedFraction*adhesionEfficiency*p.fullyCuredIncrementGc.*out.maturity;
    out.etaG=out.Gc./p.virginGc;
    elasticRatios=[p.healedEprime/p.virginEprime,p.healedEprime/p.virginEprime, ...
        p.healedShearModulus/p.virginShearModulus];
    out.etaK=sqrt(out.etaG.*elasticRatios);
    out.calibrationStatus=p.calibrationStatus;
    out.model='Uncalibrated mean-area energy closure unless supported by matching experiments';
end
