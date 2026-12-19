function result = capsuleRupture(field,parameters)
%CAPSULERUPTURE Compare explicitly supplied candidate shell failure criteria.
% field is threeRegionCapsule output, with SI stress/strain fields. parameters
% may contain tensileStrength Pa, tensileStrain, shearStrength Pa, or Weibull
% struct(sigma0,m,V0,weights). Missing criteria return NaN; no defaults fit PMMA.
% Brittle flaw G/K and cohesive shell fracture require geometry/calibration
% and remain uncomputed. These initiation candidates do not propagate a crack.
    arguments
        field (1,1) struct
        parameters (1,1) struct = struct()
    end
    result=struct('rankine',NaN,'principalStrain',NaN,'maximumShear',NaN, ...
        'probability',NaN,'hazard',NaN,'criterionCalibrated',false);
    result.peakTensile=max(field.tensileMax);
    result.peakTauMax=max(field.tauMax);
    result.candidatePoint=field.candidateFailurePoint;
    result.candidateOpeningNormal=field.candidateOpeningNormal;
    if isfield(parameters,'tensileStrength')
        positive(parameters.tensileStrength);
        result.rankine=result.peakTensile>=parameters.tensileStrength;
        result.rankineRatio=result.peakTensile/parameters.tensileStrength;
    end
    if isfield(parameters,'tensileStrain')
        positive(parameters.tensileStrain);
        result.principalStrain=max(field.peakPrincipalStrain)>=parameters.tensileStrain;
    end
    if isfield(parameters,'shearStrength')
        positive(parameters.shearStrength);
        result.maximumShear=result.peakTauMax>=parameters.shearStrength;
    end
    if isfield(parameters,'Weibull')
        w=parameters.Weibull;
        hazard=shm.damage.volumetricWeibull(field.stress,w.weights,w.sigma0,w.m,w.V0);
        result.hazard=hazard.hazard; result.probability=hazard.probability;
    end
    if isfield(parameters,'calibrationEvidence')
        result.calibrationEvidence=string(parameters.calibrationEvidence);
        result.calibrationEvidenceProvided=strlength(result.calibrationEvidence)>0;
        result.calibrationEvidenceStatus="USER_SUPPLIED_NOT_VERIFIED";
        % A citation string is provenance, not a calibration/validation gate.
        result.criterionCalibrated=false;
    end
    result.note="Candidate initiation measures are separate hypotheses; no probability combination, propagated crack, rupture neck or hydraulic access is inferred.";
end

function positive(v)
    assert(isnumeric(v)&&isscalar(v)&&isfinite(v)&&v>0, ...
        'shm:FailureParameter','Failure threshold must be positive finite scalar.');
end
