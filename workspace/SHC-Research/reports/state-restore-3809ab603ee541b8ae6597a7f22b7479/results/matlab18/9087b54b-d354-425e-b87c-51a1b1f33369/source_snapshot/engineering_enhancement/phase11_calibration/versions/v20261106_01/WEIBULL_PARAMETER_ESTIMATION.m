function out=WEIBULL_PARAMETER_ESTIMATION(data,options)
%WEIBULL_PARAMETER_ESTIMATION Proportional-load, nonuniform-volume failure MLE.
% SI: referenceStress_Pa {Nx1}, volumeWeights_m3 {Nx1}, referenceLoad_N;
% table rows: capsule_id,event,loadLower_N,loadUpper_N,referenceLoad_N,
% referenceStress_Pa,volumeWeights_m3. exact: lower=upper>0; right: upper=Inf;
% interval: 0<=lower<upper finite. Each row is one independent capsule.
% Stress maps must be independently verified tensile-principal fields before
% failure; no debond event is automatically treated as independent censoring.
% This estimates sigma0,m at FIXED V0, never V0 or a crack-path model.
    arguments
        data (1,1) struct
        options.ReferenceVolume_m3 (1,1) double {mustBeFinite,mustBePositive}
        options.InitialScalePa (1,1) double {mustBeFinite,mustBePositive}
        options.InitialShape (1,1) double {mustBeFinite,mustBePositive}
        options.Fit (1,1) logical = true
    end
    assert(all(isfield(data,{'observations','provenance','role'})), ...
        'phase11:Input','Observations, provenance and role are required.');
    assert(string(data.role)=="calibration",'phase11:HeldOut','Fitting input must be calibration role.');
    provenance=string(data.provenance);
    assert(options.InitialShape>=.05&&options.InitialShape<=200,'phase11:SearchDomain','Trial shape is restricted to the documented numerical window [0.05,200].');
    assert(any(provenance==["SYNTHETIC_TEST_ONLY","IMPORTED_REAL"]),'phase11:Provenance','Declare source provenance.');
    if provenance=="IMPORTED_REAL"
        need={'formulationId','formulationStatus','rawManifestSha256','importReportId','stressMappingReviewId','competingRiskReviewId'};
        assert(all(isfield(data,need)),'phase11:Evidence','Real input requires reviewed numerical-reduction evidence.');
        assert(string(data.formulationStatus)=="FINALIZED"&&strlength(string(data.formulationId))>0&& ...
            ~isempty(regexp(char(data.rawManifestSha256),'^[a-fA-F0-9]{64}$','once'))&& ...
            strlength(string(data.importReportId))>0&&strlength(string(data.stressMappingReviewId))>0&& ...
            strlength(string(data.competingRiskReviewId))>0,'phase11:Evidence','Incomplete evidence references.');
    end
    tab=data.observations;
    names={'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'};
    assert(istable(tab)&&height(tab)>0&&all(ismember(names,tab.Properties.VariableNames)), ...
        'phase11:Schema','Numerical reduction table is incomplete.');
    assert(numel(unique(string(tab.capsule_id)))==height(tab),'phase11:Independence','One row per independent capsule required.');
    kinds=string(tab.event);N=height(tab);stress=cell(N,1);weight=stress;
    for j=1:N
        lo=tab.loadLower_N(j);hi=tab.loadUpper_N(j);ref=tab.referenceLoad_N(j);
        assert(isfinite(lo)&&lo>=0&&isfinite(ref)&&ref>0,'phase11:Load','Invalid SI load.');
        assert((kinds(j)=="exact"&&lo>0&&hi==lo)|| ...
            (kinds(j)=="right"&&hi==Inf)|| ...
            (kinds(j)=="interval"&&isfinite(hi)&&hi>lo),'phase11:Censor','Invalid event bounds.');
        s=tab.referenceStress_Pa{j};w=tab.volumeWeights_m3{j};
        assert(isnumeric(s)&&isreal(s)&&isvector(s)&&all(isfinite(s))&&all(s>=0)&& ...
            isnumeric(w)&&isreal(w)&&isvector(w)&&numel(w)==numel(s)&& ...
            all(isfinite(w))&&all(w>=0)&&sum(w)>0,'phase11:Field','Pa tensile stress and m3 physical weights required.');
        use=s(:)>0&w(:)>0;
        assert(any(use)||kinds(j)=="right",'phase11:Field','Failure under an all-zero tensile field is incompatible.');
        stress{j}=s(use);weight{j}=w(use);
    end
    start=[0,log(options.InitialShape)];
    initialLL=likelihood(start);theta=start;flag=NaN;diagnostics=struct();
    if options.Fit
        assert(sum(kinds~="right")>=2,'phase11:Identifiability','At least two observed failures required for a trial two-parameter fit; this is not a sample-size adequacy rule.');
        best=Inf;
        for shift=[-.4,0,.4]
            [z,v,f,d]=fminsearch(@objective,start+[shift,shift], ...
                optimset('Display','off','MaxFunEvals',10000,'MaxIter',3000,'TolX',1e-9,'TolFun',1e-9));
            if v<best,best=v;theta=z;flag=f;diagnostics=d;end
        end
        assert(flag>0&&isfinite(best)&&best<1e90,'phase11:Fit','Trial likelihood optimization did not converge.');
    end
    [ll,parts]=likelihood(theta);
    out=struct('sigma0_Pa',options.InitialScalePa*exp(theta(1)),'m',exp(theta(2)), ...
        'fixedV0_m3',options.ReferenceVolume_m3,'initialLogLikelihood',initialLL, ...
        'logLikelihood',ll,'logContributions',parts,'capsuleCount',N, ...
        'exactCount',sum(kinds=="exact"),'rightCount',sum(kinds=="right"), ...
        'intervalCount',sum(kinds=="interval"),'optimizerExitFlag',flag,'optimizer',diagnostics, ...
        'provenance',provenance,'scientificValidation','NOT_ESTABLISHED', ...
        'confidenceIntervals','NOT_COMPUTED: require batch-aware profile/bootstrap and measurement-error analysis', ...
        'applicability','Independent capsules; proportional elastic pre-failure stress maps; monotone load; reviewed censoring/competing-risk assumptions');
    if provenance=="SYNTHETIC_TEST_ONLY",out.status="SYNTHETIC_SOFTWARE_VERIFICATION";
    else,out.status="FITTED_CONDITIONAL_AWAITING_IDENTIFIABILITY_AND_SCIENTIFIC_REVIEW";end

    function val=objective(z)
        % Broad numerical search guards are not material-property evidence.
        if any(~isfinite(z))||abs(z(1))>30||z(2)<log(.05)||z(2)>log(200)
            val=1e100;return
        end
        v=likelihood(z);val=-v;if ~isfinite(val),val=1e100;end
    end
    function [value,parts]=likelihood(z)
        logSigma=log(options.InitialScalePa)+z(1);shape=exp(z(2));parts=zeros(N,1);
        for jj=1:N
            lhlo=logHazard(jj,tab.loadLower_N(jj),logSigma,shape);
            hlo=exp(lhlo);
            if kinds(jj)=="exact"
                parts(jj)=log(shape)+lhlo-log(tab.loadLower_N(jj))-hlo;
            elseif kinds(jj)=="right"
                parts(jj)=-hlo;
            else
                lhhi=logHazard(jj,tab.loadUpper_N(jj),logSigma,shape);
                % log(Hhi-Hlo), then log(1-exp(-(Hhi-Hlo))).
                logDelta=lhhi+log(-expm1(min(lhlo-lhhi,0)));
                if logDelta< -35,lp=logDelta;
                elseif logDelta>35,lp=0;
                else,lp=log(-expm1(-exp(logDelta)));end
                parts(jj)=-hlo+lp;
            end
        end
        value=sum(parts);
    end
    function lh=logHazard(jj,F,logSigma,shape)
        if F==0||isempty(stress{jj}),lh=-Inf;return;end
        v=log(weight{jj}(:))-log(options.ReferenceVolume_m3)+ ...
            shape*(log(stress{jj}(:))-logSigma+log(F)-log(tab.referenceLoad_N(jj)));
        mx=max(v);lh=mx+log(sum(exp(v-mx)));
    end
end
