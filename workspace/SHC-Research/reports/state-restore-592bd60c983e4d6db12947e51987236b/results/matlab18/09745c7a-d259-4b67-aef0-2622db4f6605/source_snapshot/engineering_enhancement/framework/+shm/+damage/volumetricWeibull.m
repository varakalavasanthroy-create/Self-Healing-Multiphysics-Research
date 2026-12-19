function result = volumetricWeibull(stress,weights,sigma0,m,V0)
%VOLUMETRICWEIBULL Isotropic tensile stress-volume hazard with explicit inputs.
% stress 3x3xN Pa OR maximum principal stresses vector Pa; weights N physical
% volumes m^3. sigma0 Pa characteristic strength AT reference volume V0 m^3;
% m dimensionless. No second size scaling or extra encounter probability.
% Returned probability is conditional on supplied material calibration and
% the tensile flaw-population hypothesis; it is not experimental validation.
    arguments
        stress double {mustBeFinite,mustBeReal}
        weights double {mustBeFinite,mustBeNonnegative,mustBeReal}
        sigma0 (1,1) double {mustBeFinite,mustBePositive}
        m (1,1) double {mustBeFinite,mustBePositive}
        V0 (1,1) double {mustBeFinite,mustBePositive}
    end
    assert(isvector(weights)&&~isempty(weights),'shm:Weights','Use nonempty volume weights.');
    weights=weights(:);
    if size(stress,1)==3 && size(stress,2)==3 && ~isvector(stress)
        measures=shm.mechanics.tensorMeasures(stress);
        tensile=measures.tensileMax(:);
    else
        assert(isvector(stress),'shm:StressShape','Stress must be 3x3xN or a principal stress vector.');
        tensile=max(stress(:),0);
    end
    assert(numel(tensile)==numel(weights),'shm:Weights','One physical volume weight per stress.');
    valid=weights>0 & tensile>0;
    logTerms=log(weights(valid))-log(V0)+m*(log(tensile(valid))-log(sigma0));
    if isempty(logTerms)||all(logTerms==-Inf), H=0;
    elseif any(logTerms==Inf), H=Inf;
    else
        shift=max(logTerms); logH=shift+log(sum(exp(logTerms-shift)));
        H=exp(logH);
    end
    result.hazard=H; result.probability=-expm1(-H);
    result.volume=sum(weights); result.tensileMax=max(tensile);
    result.sigma0=sigma0; result.m=m; result.V0=V0;
    result.calibrationStatus="Conditional input parameters; provenance and calibration must be supplied by caller.";
end
