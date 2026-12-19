function summary=runFormalVerification()
%RUNFORMALVERIFICATION Freeze, verify, then screen declared finite design set.
% This is conditional design screening, never calibrated healing optimization.
    here=fileparts(mfilename('fullpath')); base=fileparts(here);
    addpath(fullfile(base,'framework')); setupFramework();
    out=fullfile(here,'runs',['run_',char(java.util.UUID.randomUUID())]); mkdir(out);
    summary=struct('outputDirectory',out,'status','STARTED','targetCalibration','OPEN');
    writeSummary();
    suite=runtests(fullfile(base,'framework','tests'));
    summary.framework=shm.recordTests(suite,'framework',out); writeSummary();
    independent=runtests(fullfile(base,'priority_validation','audit','testIndependentMechanics.m'));
    summary.independent=shm.recordTests(independent,'independent',out); writeSummary();
    save(fullfile(out,'test_objects.mat'),'suite','independent');
    assert(all([suite.Passed])&&all([independent.Passed]),'formal:Gate','Tests must pass before design screening.');
    addpath(fullfile(base,'connected_assessment'));
    connected=runConnectedAssessment(fullfile(out,'connected'),.1);
    assert(.005/connected.mechanics.specimenHalfCrack_m<=.05,'formal:Geometry','Require declared near-tip domain.');
    summary.connected=struct('scenarioGroups',numel(connected.checks),'passed',all([connected.checks.passed]));
    cfg=ProjectConfig(); cfg.crackApertureMode="derived_plane_strain";
    % Hold physical crack, loading and capsule position fixed as size varies.
    r=cfg.crackTipDistance; V0=cfg.shellVolume;
    remote=shm.mechanics.mixedModeField([cfg.stressIntensity,0,0],r,0,cfg.matrixE,cfg.matrixNu);
    domain=[cfg.crackFrontStart,cfg.crackMouthPosition];
    meanGap=(2/3)*cfg.crackApertureScale*diff(domain.^1.5)/diff(domain);
    geometry=[cfg.capsuleDiameter,cfg.shellThickness];
    [dd,hh]=ndgrid([30,40.28,50,60]*1e-6,[1,2.38,4]*1e-6);
    % Deduplicate at 1e-8 um resolution; equivalent decimal inputs can differ
    % by a binary floating-point ulp after unit conversion.
    geometry=unique(round([geometry;dd(:),hh(:)]*1e6,8),'rows','stable')*1e-6;
    orders=[2,6,12;4,10,20;6,14,28]; convergence=[];
    % A sampled peak diagnostic is separate from physical volume integration.
    [th,ph]=ndgrid(linspace(0,pi,73),(0:71)*2*pi/72);
    n=[sin(th(:)).*cos(ph(:)),sin(th(:)).*sin(ph(:)),cos(th(:))];
    row=[];
    for j=1:size(geometry,1)
        c=cfg;c.capsuleDiameter=geometry(j,1);c.shellThickness=geometry(j,2);
        hazards=zeros(3,1); peaks=hazards;
        for k=1:3
            q=shm.mechanics.shellQuadrature(c.capsuleInnerRadius,c.capsuleOuterRadius,orders(k,1),orders(k,2),orders(k,3));
            f=shm.mechanics.threeRegionCapsule(remote.stress(:,:,1),q.points,c,Interfaces=false);
            w=shm.damage.volumetricWeibull(f.stress,q.weights,120e6,4,V0);
            hazards(k)=w.hazard;
            peaks(k)=f.peakTensile;
        end
        surface=shm.mechanics.threeRegionCapsule(remote.stress(:,:,1), ...
            [q.points;c.capsuleInnerRadius*n;c.capsuleOuterRadius*n],c,Interfaces=false);
        err=abs(hazards(3)-hazards(2))/max(hazards(3),realmin);
        convergence=[convergence;c.capsuleDiameter,c.shellThickness,hazards',err]; %#ok<AGROW>
        for density=[2e11,1e12,2e12]
            phi=density*pi*c.capsuleDiameter^3/6;
            if phi>.10,continue;end % Declared envelope, not proof of strength.
            pf=-expm1(-hazards(3));
            pfLow=-expm1(-hazards(3)*(120/400)^4);
            pfHigh=-expm1(-hazards(3)*(120/40)^4);
            volumeBand=density*2*c.capsuleInnerRadius*c.coreVolume;
            % Expected available volume in an ideal core-intersection band.
            % Access and retention not measured: use explicit q_access factor.
            nominalSupply=volumeBand*pf;
            lowerSupply=volumeBand*pfLow; upperSupply=volumeBand*pfHigh;
            row=[row;c.capsuleDiameter,c.shellThickness,density,phi,surface.peakTensile, ...
                pf,pfLow,pfHigh,nominalSupply,lowerSupply,upperSupply, ...
                nominalSupply/meanGap,lowerSupply/meanGap]; %#ok<AGROW>
        end
    end
    assert(all(convergence(:,end)<.005),'formal:Quadrature','Hazard refinement exceeds 0.5 percent.');
    design=array2table(row,'VariableNames',{'D_m','t_m','n_m3','phi','peakTensile_Pa', ...
        'Pf_nominal','Pf_sigma400','Pf_sigma40','supply_nominal_m','supply_sigma400_m', ...
        'supply_sigma40_m','capacity_nominal','capacity_sigma400'});
    isPareto=true(height(design),1);
    for j=1:height(design)
        better=design.supply_sigma400_m>=design.supply_sigma400_m(j)&design.phi<=design.phi(j);
        strict=design.supply_sigma400_m>design.supply_sigma400_m(j)|design.phi<design.phi(j);
        isPareto(j)=~any(better&strict);
    end
    design.pareto=isPareto;
    writetable(design,fullfile(out,'design_screen.csv'));
    writetable(design(isPareto,:),fullfile(out,'finite_grid_pareto.csv'));
    writematrix(convergence,fullfile(out,'hazard_refinement.csv'));
    [~,best]=max(design.supply_sigma400_m);
    [~,bestNominal]=max(design.supply_nominal_m);
    summary.optimization=struct('method','Exhaustive declared finite grid; no continuous-global claim', ...
        'designCount',height(design),'geometryCount',size(geometry,1), ...
        'bestGridDesign',table2struct(design(best,:)), ...
        'nominalBestGridDesign',table2struct(design(bestNominal,:)), ...
        'paretoCount',sum(isPareto),'maxHazardRefinementError',max(convergence(:,end)), ...
        'fixedPosition_m',r,'fixedReferenceVolume_m3',V0,'fixedMeanGap_m',meanGap, ...
        'fixedWeibullM',4,'sigma0Endpoints_Pa',[40e6,400e6], ...
        'maxVolumeFraction',.10,'accessFactorRange',[0,1], ...
        'unconditionalWorstAccessSupply',0, ...
        'scope','Volume-supply opportunity conditional on assumed access; not healed toughness or matrix integrity');
    % Existing local OAT remains a separately labelled synthetic study.
    sensitivityFolder=fullfile(out,'local_sensitivity');mkdir(sensitivityFolder);
    sensitivity=shm.runConditionalSensitivity(sensitivityFolder,cfg);
    summary.sensitivity=struct('inputCount',numel(sensitivity.parameters),'fraction',sensitivity.fraction,'scope',sensitivity.scope);
    save(fullfile(out,'screening_state.mat'),'cfg','design','convergence','sensitivity','V0','r','meanGap');
    summary.status='VERIFIED_CONDITIONAL_DESIGN_SCREEN_COMPLETED'; writeSummary();
    disp(summary.optimization);
    function writeSummary()
        fid=fopen(fullfile(out,'summary.json'),'w');
        c=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(summary,PrettyPrint=true));
    end
end
