function report=runStudy(outputDirectory)
%RUNSTUDY Seven signed loading families, conditional nominal/UQ/convergence study.
% Assumed shell hazard parameters are archival sensitivity inputs. Chemistry,
% neck and healing examples are explicitly SYNTHETIC. No experiment or ANSYS
% solve is performed. Call the verified phase manager runEnhancementStudy.
    assert(isfolder(outputDirectory),'shm:StudyOutput','Existing run output directory required.');
    cfg=ProjectConfig(); cfg.crackApertureMode="derived_plane_strain";
    cfg.nTheta=181; cfg.nRadial=21;
    E=cfg.matrixE; nu=cfg.matrixNu; Ep=E/(1-nu^2); mu=E/(2*(1+nu));
    modeNames=["I","II","III","I_II","I_III","II_III","I_II_III"]';
    directions=[1,0,0;0,1,0;0,0,1;1,1,0;1,0,1;0,1,1;1,1,1];
    targetG=cfg.stressIntensity^2/Ep;
    quad=shm.mechanics.shellQuadrature(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,4,10,20);
    [angle,azimuth]=ndgrid(linspace(0,pi,73),(0:71)*2*pi/72);
    normals=[sin(angle(:)).*cos(azimuth(:)),sin(angle(:)).*sin(azimuth(:)),cos(angle(:))];
    peakPoints=[quad.points;cfg.capsuleInnerRadius*normals;cfg.capsuleOuterRadius*normals];
    Kvalues=zeros(7,3); G=zeros(7,1); peak=zeros(7,1); shear=peak; probability=peak;
    fillFraction=peak; fluxError=peak; minimumAperture=peak; candidate=zeros(7,3);
    [flow,cure,recovery]=syntheticInputs(); flow.x=linspace(cfg.crackFrontStart,cfg.crackMouthPosition,201)';
    flow.width=cfg.crackDepth; flow.availableVolume=cfg.coreVolume;
    flow.inletResistanceGeometry=shm.transport.ruptureNeckResistance(cfg.shellThickness,2e-6);
    fieldCell=cell(7,1); transportCell=cell(7,1);
    for j=1:7
        d=directions(j,:); base=(d(1)^2+d(2)^2)/Ep+d(3)^2/(2*mu);
        Kvalues(j,:)=d*sqrt(targetG/base);
        remote=shm.mechanics.mixedModeField(Kvalues(j,:),cfg.crackTipDistance,0,E,nu);
        capsule=shm.mechanics.threeRegionCapsule(remote.stress(:,:,1),quad.points,cfg,Interfaces=false);
        peakSearch=shm.mechanics.threeRegionCapsule(remote.stress(:,:,1),peakPoints,cfg,Interfaces=false);
        w=shm.damage.volumetricWeibull(capsule.stress,quad.weights, ...
            cfg.shellSigma0Nominal,cfg.shellWeibullMNominal,cfg.shellVolume);
        fracture=shm.mechanics.mixedModeFractureCriterion(Kvalues(j,:),E,nu);
        peak(j)=peakSearch.peakTensile; shear(j)=peakSearch.peakTauMax;
        probability(j)=w.probability; candidate(j,:)=peakSearch.candidateFailurePoint; G(j)=fracture.G;
        jump=shm.mechanics.faceJumps(Kvalues(j,:),flow.x,E,nu);
        gap=shm.transport.aperture(jump.opening(:),0,0,true);
        flow.gap=gap.gap; minimumAperture(j)=min(flow.gap);
        % This computes a declared conditional-on-rupture transport scenario.
        % Pf is reported separately; no deterministic shell strength invented.
        flow.ruptured=true;
        transport=shm.transport.finiteReservoir(flow,cure);
        fillFraction(j)=transport.fillingFraction; fluxError(j)=transport.fluxRelativeError;
        capsule.peakSearch=struct('pointCount',size(peakPoints,1),'peakTensile',peak(j), ...
            'candidatePoint',candidate(j,:),'angularStepDeg',[2.5,5]);
        fieldCell{j}=capsule; transportCell{j}=transport;
    end
    cases=table(modeNames,Kvalues(:,1),Kvalues(:,2),Kvalues(:,3),G,peak,shear,probability, ...
        minimumAperture,fillFraction,fluxError,candidate(:,1),candidate(:,2),candidate(:,3), ...
        'VariableNames',{'case','KI_Pa_sqrt_m','KII_Pa_sqrt_m','KIII_Pa_sqrt_m','G_J_m2', ...
        'sampledPeakTensile_Pa','sampledPeakShear_Pa','assumedWeibullPf','minimumGap_m', ...
        'conditionalFillingFraction','fluxQuadratureRelativeError','candidateX_m','candidateY_m','candidateZ_m'});
    writetable(cases,fullfile(outputDirectory,'seven_mode_cases.csv'));
    save(fullfile(outputDirectory,'seven_mode_fields.mat'),'fieldCell','transportCell','cfg','quad','cases');

    [baseFlow,baseCure]=syntheticInputs(); k=cfg.crackApertureScale;
    levels=[21,41,81,161,321]'; arrival=zeros(size(levels)); error=arrival;
    for j=1:numel(levels)
        baseFlow.x=linspace(cfg.crackFrontStart,2e-3,levels(j))'; baseFlow.gap=k*sqrt(baseFlow.x);
        t=shm.transport.finiteReservoir(baseFlow,baseCure); L=t.front(end); x0=baseFlow.x(1);
        A=baseFlow.gamma*cosd(baseFlow.thetaDeg)*k/(12*baseCure.muReference);
        exact=(x0^(-.5)*(L^2-x0^2)/2-2*(L^1.5-x0^1.5)/3)/A ...
            +baseCure.muReference*baseFlow.width*k^2*baseFlow.inletResistanceGeometry*(L^2-x0^2)/ ...
            (4*baseFlow.gamma*cosd(baseFlow.thetaDeg));
        arrival(j)=t.flowStopTime; error(j)=abs(arrival(j)-exact)/exact;
    end
    geometryConvergence=table(levels,arrival,error);
    writetable(geometryConvergence,fullfile(outputDirectory,'aperture_discretization_convergence.csv'));
    convergence=shm.validation.convergenceReview(1./(levels-1),arrival,2e-4);
    assert(convergence.converged&&error(end)<2e-4,'shm:ConvergenceGate','Profile integration refinement failed.');
    timeTol=[1e-4,1e-6,1e-8]'; timeArrival=zeros(3,1);
    [baseFlow,baseCure]=syntheticInputs();
    for j=1:3
        baseFlow.relTol=timeTol(j); baseFlow.absTol=timeTol(j)*.01;
        tt=shm.transport.finiteReservoir(baseFlow,baseCure); timeArrival(j)=tt.flowStopTime;
    end
    writetable(table(timeTol,timeArrival),fullfile(outputDirectory,'ode_tolerance_convergence.csv'));
    assert(abs(diff(timeArrival(end-1:end)))/timeArrival(end)<1e-4, ...
        'shm:ConvergenceGate','ODE tolerance convergence failed.');

    population=monteCarloHealingChain(cfg,Samples=20000,Seed=cfg.seed);
    populationSummary=struct('sampleCount',population.samples,'seed',population.seed, ...
        'coverageUpperBound',population.coverageFraction,'volumePerArea',population.deliveredVolumePerArea, ...
        'scope','Corrected joint Mode-I Monte Carlo with assumed failure/release distributions; not physical recovery');
    save(fullfile(outputDirectory,'corrected_population.mat'),'population','populationSummary');
    fid=fopen(fullfile(outputDirectory,'population_summary.json'),'w');
    fprintf(fid,'%s',jsonencode(populationSummary,PrettyPrint=true)); fclose(fid);

    sensitivity=shm.runConditionalSensitivity(outputDirectory,cfg);
    [~,syntheticCure,recovery]=syntheticInputs();
    syntheticCure.Apropagation=1; syntheticCure.Anetwork=1;
    reaction=shm.cure.rompHistory(syntheticCure,10);
    recoveryHistory=shm.healing.modeDependentRecovery(reaction.network,.5,1,recovery);
    writetable(table(reaction.time,reaction.alpha,reaction.network,reaction.temperature, ...
        recoveryHistory.etaG(:,1),recoveryHistory.etaG(:,2),recoveryHistory.etaG(:,3), ...
        'VariableNames',{'time_s','syntheticROMPConversion','syntheticNetwork','temperature_K','etaGI','etaGII','etaGIII'}), ...
        fullfile(outputDirectory,'synthetic_cure_recovery.csv'));
    report=struct('status','EXECUTED_CONDITIONAL','loadComparison','Equal original-plane G across seven families', ...
        'sevenModeCases',cases,'population',populationSummary,'profileConvergence',convergence, ...
        'sensitivityScope',sensitivity.scope,'chemistryCalibration','SYNTHETIC_NOT_TARGET_VALIDATION', ...
        'targetFormulationStatus','OPEN_TARGET_FORMULATION', ...
        'mechanicalFailureCalibration','ASSUMED_SENSITIVITY_PARAMETERS', ...
        'ANSYS','NOT_EXECUTED_SOLVER_UNAVAILABLE','Fluent','NOT_EXECUTED_SOLVER_UNAVAILABLE', ...
        'experimentalValidation','NOT_EXECUTED_NO_MATCHING_DATA');
end
