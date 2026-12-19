function result = mixedModeFractureCriterion(K,E,nu,plane,options)
%MIXEDMODEFRACTURECRITERION Energy/mixity and a separate planar MTS candidate.
% Gc is [] (no decision), an explicitly supplied positive scalar (declared
% mode-independent assumption), or @(mixity) returning critical J/m^2 for
% this original-plane advance. No front twist, contact or propagation solve.
    arguments
        K (1,3) double {mustBeFinite,mustBeReal}
        E (1,1) double {mustBeFinite,mustBePositive}
        nu (1,1) double {mustBeFinite}
        plane (1,1) string = "strain"
        options.Gc = []
        options.MTSCritical (1,1) double = NaN
    end
    assert(nu>-1&&nu<.5,'shm:InvalidElasticity','Require -1 < nu < .5.');
    switch plane
        case {"strain","plane strain"}, complianceFactor=(1-nu)*(1+nu);
        case {"stress","plane stress"}, complianceFactor=1;
        otherwise, error('shm:Plane','plane must be strain or stress.');
    end
    % Scale before squaring. K^2/E can be finite even when K^2 alone
    % overflows. Mode fractions and energy-equivalent K do not depend on E.
    factors=[complianceFactor,complianceFactor,1+nu];
    sqrtG=(K/sqrt(E)).*sqrt(factors);
    scaleK=max(abs(K));
    result.K=K;
    result.Gmodes=sqrtG.^2;
    result.G=norm(sqrtG)^2;
    result.energyFractions=nan(1,3);
    result.psiII=NaN; result.psiIII=NaN;
    result.Kenergy=0;
    if any(K(1:2)~=0), result.psiII=atan2(K(2),K(1)); end
    if scaleK>0
        normalizedK=K/scaleK;
        normalizedEnergy=normalizedK.*sqrt(factors);
        result.energyFractions=(normalizedEnergy/norm(normalizedEnergy)).^2;
        modeIIIfactor=sqrt((1+nu)/complianceFactor);
        result.psiIII=atan2(modeIIIfactor*normalizedK(3),hypot(normalizedK(1),normalizedK(2)));
        result.Kenergy=scaleK*norm([normalizedK(1:2),modeIIIfactor*normalizedK(3)]);
    end
    result.openFaceAdmissible=K(1)>=0;
    result.criterion="Original-plane 3-D energy test; requires user-supplied mode/orientation/history-specific Gc. Does not select a 3-D crack path.";
    result.Gc=NaN; result.energyRatio=NaN; result.initiates=NaN;
    if ~isempty(options.Gc)
        if isa(options.Gc,'function_handle'), gc=options.Gc(result);
        else, gc=options.Gc; end
        assert(isnumeric(gc)&&isscalar(gc)&&isfinite(gc)&&gc>0, ...
            'shm:FractureEnergy','Gc must supply a positive finite J/m^2.');
        result.Gc=gc; result.energyRatio=result.G/gc;
        if result.openFaceAdmissible, result.initiates=result.energyRatio>=1; end
    end
    % All stationary angles follow t=tan(theta/2): 2*KII*t^2-KI*t-KII=0.
    candidates=[-pi,0,pi];
    inPlaneScale=max(abs(K(1:2))); inPlane=[0,0];
    if inPlaneScale>0, inPlane=K(1:2)/inPlaneScale; end
    if inPlane(2)~=0
        rootsT=roots([2*inPlane(2),-inPlane(1),-inPlane(2)]);
        candidates=[candidates,2*atan(rootsT(:).')];
    end
    kt=inPlaneScale*(inPlane(1)*cos(candidates/2).^3-3*inPlane(2)*sin(candidates/2).*cos(candidates/2).^2);
    [peak,idx]=max(kt);
    result.MTS2D=struct('theta',candidates(idx),'Kt',max(peak,0), ...
        'applicable',K(3)==0 && K(1)>=0,'critical',options.MTSCritical,'initiates',NaN);
    if ~isnan(options.MTSCritical)
        assert(isfinite(options.MTSCritical)&&options.MTSCritical>0, ...
            'shm:MTSCritical','MTS critical K must be positive.');
        if result.MTS2D.applicable
            result.MTS2D.initiates=peak>=options.MTSCritical;
        end
    end
end
