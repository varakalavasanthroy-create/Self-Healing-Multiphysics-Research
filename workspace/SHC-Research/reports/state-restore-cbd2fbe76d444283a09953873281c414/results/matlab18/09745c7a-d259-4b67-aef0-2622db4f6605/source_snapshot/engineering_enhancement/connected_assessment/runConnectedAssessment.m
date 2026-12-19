function report=runConnectedAssessment(outputDirectory,halfCrack)
%RUNCONNECTEDASSESSMENT Reproducible conditional chain, never target calibration.
    here=fileparts(mfilename('fullpath'));
    addpath(fullfile(fileparts(here),'framework')); setupFramework();
    if nargin==0, outputDirectory=fullfile(here,'results'); end
    if ~isfolder(outputDirectory), mkdir(outputDirectory); end
    cfg=ProjectConfig(); cfg.crackApertureMode="derived_plane_strain";
    E=cfg.matrixE; nu=cfg.matrixNu; Ep=E/(1-nu^2);
    q=shm.mechanics.shellQuadrature(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,6,14,28);
    [th,ph]=ndgrid(linspace(0,pi,73),(0:71)*2*pi/72);
    n=[sin(th(:)).*cos(ph(:)),sin(th(:)).*sin(ph(:)),cos(th(:))];
    pts=[q.points;cfg.capsuleInnerRadius*n;cfg.capsuleOuterRadius*n];
    % Far-field specimen is an explicit infinite central-crack idealization.
    if nargin<2, halfCrack=1e-3; end
    validateattributes(halfCrack,{'double'},{'scalar','real','finite','positive'});
    a=halfCrack; Y=1; area=10e-6; K=cfg.stressIntensity;
    sigmaRemote=K/(Y*sqrt(pi*a));
    local=shm.mechanics.mixedModeField([K,0,0],cfg.crackTipDistance,0,E,nu);
    shell=shm.mechanics.threeRegionCapsule(local.stress(:,:,1),pts,cfg,Interfaces=false);
    volumeField=shm.mechanics.threeRegionCapsule(local.stress(:,:,1),q.points,cfg,Interfaces=false);
    w=shm.damage.volumetricWeibull(volumeField.stress,q.weights, ...
        cfg.shellSigma0Nominal,cfg.shellWeibullMNominal,cfg.shellVolume);
    pfTarget=.5; multiplier=(-log1p(-pfTarget)/w.hazard)^(1/cfg.shellWeibullMNominal);
    % Strength sigma0 is NOT a deterministic tensile strength.
    m=struct('KI_Pa_sqrt_m',K,'G_PlaneStrain_J_m2',K^2/Ep, ...
        'GIc_PlaneStress_J_m2',cfg.matrixKIc^2/E, ...
        'GIc_PlaneStrain_J_m2',cfg.matrixKIc^2/Ep, ...
        'remoteStress_Pa',sigmaRemote,'illustrativeForce_N',sigmaRemote*area, ...
        'specimenHalfCrack_m',a,'geometryFactor',Y,'specimenArea_m2',area, ...
        'sampledShellPeak_Pa',shell.peakTensile,'stressAmplification',shell.peakTensile/sigmaRemote, ...
        'assumedWeibullPf',w.probability,'hazard',w.hazard,'V0_m3',cfg.shellVolume, ...
        'PfTarget',pfTarget,'formalKAtPfTarget',multiplier*K, ...
        'formalRemoteStressAtPfTarget_Pa',multiplier*sigmaRemote, ...
        'matrixCriticalRemoteStress_Pa',cfg.matrixKIc/(Y*sqrt(pi*a)), ...
        'formalThresholdExceedsMatrixKIc',multiplier*K>cfg.matrixKIc, ...
        'deterministicRuptureStress_Pa',NaN);
    % Scaling is verified against a second full tensor solve and hazard integral.
    shell2=shm.mechanics.threeRegionCapsule(2*local.stress(:,:,1),pts,cfg,Interfaces=false);
    vf2=shm.mechanics.threeRegionCapsule(2*local.stress(:,:,1),q.points,cfg,Interfaces=false);
    w2=shm.damage.volumetricWeibull(vf2.stress,q.weights, ...
        cfg.shellSigma0Nominal,cfg.shellWeibullMNominal,cfg.shellVolume);
    assert(abs(shell2.peakTensile/shell.peakTensile-2)<1e-10);
    assert(abs(w2.hazard/w.hazard-2^cfg.shellWeibullMNominal)<1e-9);
    assert(abs(-expm1(-w.hazard*multiplier^cfg.shellWeibullMNominal)-pfTarget)<1e-12);
    [flow,cure,recovery]=syntheticInputs();
    flow.x=linspace(cfg.crackFrontStart,cfg.crackMouthPosition,401)';
    jump=shm.mechanics.faceJumps([K,0,0],flow.x,E,nu);
    flow.gap=jump.opening(:); flow.width=cfg.crackDepth;
    flow.availableVolume=cfg.coreVolume;
    % 2 um neck is an assumption, not an output of initiation mechanics.
    flow.inletResistanceGeometry=shm.transport.ruptureNeckResistance(cfg.shellThickness,2e-6);
    flow.timeEnd=10000;
    cure.Apropagation=1e-3; cure.Anetwork=5e-4; cure.viscosityExponent=2;
    % active0=1 mol/m3 is ONLY a normalization fixture; kp*ca is illustrative.
    % Neither generation nor concentration of target catalyst is selected.
    recovery.virginGc(1)=m.GIc_PlaneStrain_J_m2;
    recovery.virginEprime=Ep; recovery.healedEprime=Ep;
    recovery.virginShearModulus=E/(2*(1+nu)); recovery.healedShearModulus=recovery.virginShearModulus;
    names=["Intact capsule","Ruptured, connected (synthetic cure)", ...
        "Ruptured, closed smooth shear path","Shell 94% viscosity reference (nonreacting, 20 C)"];
    scenarios=cell(1,4); checks=struct('name',{},'passed',{});
    for j=1:4
        p=flow; c=cure;
        if j==1, p.ruptured=false; end
        if j==3, p.gap=zeros(size(p.gap)); end
        if j==4
            c.Apropagation=0; c.Anetwork=0; c.muReference=.004;
            c.temperature0=293.15; c.ambientTemperature=293.15;
            c.viscosityReferenceTemperature=293.15;
        end
        t=shm.transport.finiteReservoir(p,c);
        wetted=(t.front(end)-p.x(1))/(p.x(end)-p.x(1));
        if ~p.ruptured||any(p.gap<=0), wetted=0; end
        % Piston-front, one connected strip only: this is area, not volume fill.
        rec=shm.healing.modeDependentRecovery(t.chemistry.network,wetted,1,recovery);
        idx=unique(round(linspace(1,numel(t.time),min(220,numel(t.time)))));
        ci=unique(round(linspace(1,numel(t.chemistry.time),min(220,numel(t.chemistry.time)))));
        s=struct('name',char(names(j)),'calculationStatus','CALCULATED_CONDITIONAL', ...
            'calibrationStatus','NOT_CALIBRATED','validationStatus','NO_TARGET_EXPERIMENTS', ...
            'rupturedAssumption',p.ruptured,'connectedGap',all(p.gap>0), ...
            'availableVolume_m3',p.availableVolume,'domainVolume_m3',t.domainVolume, ...
            'deliveredVolume_m3',t.filledVolume(end),'filledFraction',t.fillingFraction, ...
            'wettedAreaFraction',wetted,'flowStop_s',t.flowStopTime,'stopReason',t.stopReason, ...
            'peakFlow_m3_s',max(t.flowRate),'fluxRelativeError',t.fluxRelativeError, ...
            'alpha',t.chemistry.alpha(end),'beta',t.chemistry.network(end), ...
            'gel_s',t.chemistry.gelTime,'etaG',rec.etaG(end,:), ...
            'healedGc_J_m2',rec.Gc(end,:),'viscosity_Pa_s',c.muReference, ...
            'temperature_K',c.temperature0,'time_s',t.time(idx), ...
            'volume_m3',t.filledVolume(idx),'Q_m3_s',t.flowRate(idx), ...
            'cureTime_s',t.chemistry.time(ci),'conversion',t.chemistry.alpha(ci), ...
            'network',t.chemistry.network(ci),'etaGHistory',rec.etaG(ci,:), ...
            'assumptions','Static broad slit; vented core and gas; entire core available after assumed connected rupture; 2 um neck; uniform chemistry age; no FSI/contact evolution. Recovery coefficients and adhesion=1 are synthetic.');
        if j==1||j==3
            % No target interface chemistry when no liquid reaches the crack.
            s.alpha=NaN; s.beta=NaN; s.gel_s=NaN;
            s.conversion=[]; s.network=[]; s.cureTime_s=[]; s.etaGHistory=[];
            assert(s.deliveredVolume_m3==0&&all(s.etaG==0));
        end
        assert(s.deliveredVolume_m3<=p.availableVolume*(1+1e-8));
        assert(wetted>=0&&wetted<=1&&all(rec.Gc(end,:)<=wetted*recovery.fullyCuredIncrementGc+1e-8));
        assert(t.fluxRelativeError<.005);
        if j==2
            exact=1-exp(-1e-3*t.chemistry.time);
            assert(max(abs(exact-t.chemistry.alpha))<1e-6);
            assert(isfinite(t.chemistry.gelTime));
        end
        scenarios{j}=s;
        checks(end+1)=struct('name',char(names(j)), 'passed',true); %#ok<AGROW>
    end
    report=struct('generatedUTC',char(datetime('now','TimeZone','UTC')), ...
        'scope','Conditional connected calculation, not scientifically validated target material', ...
        'formulationStatus','OPEN','mechanics',m,'scenarios',{scenarios}, ...
        'checks',checks,'matlabVersion',version, ...
        'targetRecoveryStatus','UNIDENTIFIED: target mode toughness, adhesion and cure laws missing', ...
        'literatureGelReference',struct('source','10.1021/acsomega.5c09864', ...
        'catalystMassFraction',.0004,'temperature_K',328.15,'crossoverGel_s',1182, ...
        'transferStatus','EXTERNAL_FORMULATION_REFERENCE_ONLY_NOT_TARGET_KINETICS'));
    fid=fopen(fullfile(outputDirectory,'connected_results.json'),'w');
    cleanup=onCleanup(@()fclose(fid)); fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
    save(fullfile(outputDirectory,'connected_results.mat'),'report','cfg','flow','cure','recovery','q');
    disp(m); disp(struct2table(checks));
end
