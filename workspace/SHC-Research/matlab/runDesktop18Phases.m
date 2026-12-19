function report=runDesktop18Phases(projectRoot,outputDirectory,enhancement)
%RUNDESKTOP18PHASES Execute numbered MATLAB software phases with honest gates.
% Phase 0 is setup. Phases 1-10 follow corrected_model numbering; 11-18 follow
% the latest calibration roadmap, not the older 13-row framework deliverables.
% A software/demo execution never completes an absent physical calibration.
    originalPath=path; restorePath=onCleanup(@()path(originalPath));
    report=struct('status','RUNNING','matlabVersion',version, ...
        'scientificValidation','NOT_ESTABLISHED','sourceRoot',enhancement, ...
        'numbering','Phase0 setup; corrected_model 1-10; latest calibration roadmap 11-18', ...
        'phases',struct([]));
    persist();
    try
        verifyDir=fullfile(outputDirectory,'verification');mkdir(verifyDir);
        verification=runImportedVerification(projectRoot,verifyDir,false,true,enhancement);
        report.verification=verification;
        framework=fullfile(enhancement,'framework');addpath(framework);setupFramework();
        support=fullfile(projectRoot,'matlab','phase18');addpath(support);
        addpath(fullfile(enhancement,'phase11_calibration','versions','v20261106_01'));
        addpath(fullfile(enhancement,'phases12_18','v20261106_01'));
        checks=runtests(fullfile(support,'testPhase18Orchestration.m'));
        report.orchestrationTests=shm.recordTests(checks,'phase18_orchestration',verifyDir);
        assert(~isempty(checks)&&all([checks.Passed])&&~any([checks.Incomplete]), ...
            'shc:VerificationGate','New orchestration tests failed.');
        cfg=ProjectConfig(McSamples=20000,McLevels=[100,1000,10000,20000],AnimationFrames=12);
        % Preserve historical prescribed-aperture regression in phases 1-8.
        % The enhanced study separately uses load-consistent derived COD.
        report.configuration=cfg.toStruct();
        setup=runPhase0(cfg);saveData(0,setup);report.phase0='EXECUTED_SETUP';persist();
        names={ 'Materials','Geometry','Crack field','Three-region elasticity', ...
            'Encounter and rupture','Release and transport','Capsule population', ...
            'Integrated conditional chain','Verification and conditional study', ...
            'Conditional uncertainty and finite-grid design','Weibull identification software', ...
            'Transport ledger demonstration','Effective ROMP fit demonstration', ...
            'Mode-dependent recovery reduction','Parameter uncertainty propagation', ...
            'Versioned evidence categorization','Gated finite-grid design ranking', ...
            'Held-out assessment demonstration'};
        for phase=1:18
            folder=fullfile(outputDirectory,sprintf('phase_%02d',phase));mkdir(folder);
            result=executePhase(phase,folder);
            saveData(phase,result);
            physical='NOT_CALIBRATED_OR_VALIDATED';
            if phase<=4,physical='CONDITIONAL_MATHEMATICAL_MODEL';end
            record=struct('phase',phase,'name',names{phase},'softwareStatus','EXECUTED', ...
                'targetStatus',physical,'outputDirectory',folder);
            if isempty(report.phases),report.phases=record;
            else,report.phases(end+1)=record;end
            persist();
        end
        report.status='ALL_18_SOFTWARE_PHASES_EXECUTED';persist();
    catch problem
        report.status='FAILED';report.error=struct('identifier',problem.identifier,'message',problem.message);
        persist();rethrow(problem);
    end
    function result=executePhase(number,folder)
        switch number
            case {1,2,3,5,6,7,8}
                callback=str2func(sprintf('runPhase%d',number));result=callback(cfg);
            case 4
                shell=crackTipShellStress(cfg);remote=crackTipShellStress(cfg,Loading="remote");
                limits=verifyThreeRegionLimits(cfg);assert(limits.allPass,'shc:Mechanics','Limit check failed.');
                bench=regressionBenchmarks();
                actual=[shell.maxPrincipal,remote.maxPrincipal,shell.C2,remote.C2]/1e6;
                expected=[bench.sigma1CrackTipMPa,bench.sigma1RemoteMPa,bench.c2CrackTipMPa,bench.c2RemoteMPa];
                error=abs(actual-expected)./abs(expected);
                assert(all(error<bench.relativeTolerance),'shc:Regression','Original mechanics benchmark changed.');
                result=struct('shell',shell,'remote',remote,'limits',limits,'relativeRegressionError',error, ...
                    'scope','Evaluated kernels with numerical equilibrium tests, not a runtime symbolic proof');
            case 9
                result=shm.runStudy(folder);
                result.softwareVerification=report.verification;
                result.Simulink='NOT_EXECUTED_TOOLBOX_UNAVAILABLE';
                result.PDE='NOT_EXECUTED_TOOLBOX_UNAVAILABLE';
            case 10
                small=cfg;small.nTheta=91;small.nRadial=11;
                uq=uncertaintyQuantification(small,Samples=128,MorrisTrajectories=4,SobolBaseSamples=128);
                grid=shcConditionalGrid(cfg);
                result=struct('uncertainty',uq,'grid',grid, ...
                    'scope','Conditional low-budget screening; not converged posterior/global optimization', ...
                    'excludedOptimizers','fmincon/gamultiobj unavailable; original optimizer tests remain excluded');
            case 11
                exportSyntheticFitFixture(folder);
                result=jsondecode(fileread(fullfile(folder,'synthetic_fit_oracle.json')));
            case 12
                [f,c]=syntheticInputs();c.Apropagation=0;c.Anetwork=0;
                model=shm.transport.finiteReservoir(f,c);filled=model.filledVolume(end)*f.rho;
                ledger=struct('initial',f.availableVolume*f.rho,'retainedCore',f.availableVolume*f.rho-filled, ...
                    'inTransit',0,'inCrackLiquid',filled,'inCrackPolymer',0,'escaped',0,'tolerance_kg',1e-20);
                result=DCPD_TRANSPORT_VALIDATION(f,c,ledger);
                result.ledger=ledger;result.ledgerProvenance='MODEL_DERIVED_SOFTWARE_FIXTURE_NOT_MEASURED';
            case 13
                time=(0:100:4000)';alpha=-expm1(-.001*time);network=(1-exp(-.0005*time)).^2;
                d=struct('time_s',time,'alpha',alpha,'network',network,'alphaStd',.01,'networkStd',.01, ...
                    'temperature_K',298.15,'role','calibration','constantActivityAssumption',true,'provenance','SYNTHETIC_TEST_ONLY');
                result=ROMP_PARAMETER_ESTIMATION(d);
                assert(abs(result.propagationEffective_s_inv/.001-1)<1e-5&& ...
                    abs(result.networkEffective_s_inv/.0005-1)<1e-5,'shc:Fit','Synthetic effective-rate fit failed.');
            case 14
                pairs=table(["fixture_a";"fixture_b";"fixture_c"],["I";"II";"III"], ...
                    [100;200;300],[120;100;60],true(3,1),true(3,1), ...
                    VariableNames={'pair_id','mode','virginGc_J_m2','healedGc_J_m2','matchedConditions','modePartitionReviewed'});
                reduced=MODE_I_II_III_CALIBRATION(pairs);writetable(reduced,fullfile(folder,'synthetic_recovery.csv'));
                result=struct('reduction',reduced,'provenance','SYNTHETIC_DEMONSTRATION','targetValidation','NOT_ESTABLISHED');
            case 15
                % Coordinate mean/covariance are assigned, not a measured posterior.
                T=298.15;factor=2*.032*cosd(25)/(.008*10e-6);
                result=propagateParameterUncertainty(@(x)factor*exp(x(2)-x(1)),[0,0],[.04,.01;.01,.01],2000,73);
                result.coordinateNames={'log_viscosity_ratio','log_tension_ratio'};
                result.outputUnit='s^-1';result.temperature_K=T;
                result.provenance='SYNTHETIC_ASSIGNED_COVARIANCE';
                assert(result.failureFraction==0,'shc:Uncertainty','Assigned-coordinate propagation failed.');
            case 16
                entry=struct('value',.008,'unit','Pa s','formulationId','OPEN', ...
                    'temperatureRangeK',[293,303],'provenance','ASSUMED');
                result=shcEvidenceCategory(struct('mu',entry),{'mu'},'OPEN',298.15);
                result.missingTargetInputs=shcEvidenceCategory(struct(),{'calibratedStrength','measuredViscosity'},'OPEN',298.15);
                result.record=entry;result.schemaVersion=1;
            case 17
                result=shcConditionalGrid(cfg);writetable(result.candidates,fullfile(folder,'conditional_candidates.csv'));
                writetable(result.pareto,fullfile(folder,'conditional_pareto.csv'));
            case 18
                fit=jsondecode(fileread(fullfile(outputDirectory,'phase_13','phase_summary.json')));
                time=(50:100:3950)';observed=-expm1(-.001*time);
                prediction=-expm1(-fit.propagationEffective_s_inv*time);
                rows=table(repmat("synthetic_holdout",numel(time),1),repmat("held_out",numel(time),1), ...
                    repmat("dimensionless",numel(time),1),observed,prediction, ...
                    VariableNames={'batch_id','role','unit','observed','predicted'});
                result=shcHeldOutMetrics(rows,"synthetic_fit","dimensionless");
                result.provenance='SYNTHETIC_SELF_CONSISTENCY_NOT_EXTERNAL_VALIDATION';
                result.physicalHeldOutStatus='BLOCKED_NO_LOCKED_INDEPENDENT_MEASUREMENTS';
                assert(result.RMSE<1e-5,'shc:Heldout','Synthetic fitted curve failed held-out-time check.');
                writetable(rows,fullfile(folder,'synthetic_heldout.csv'));
        end
    end
    function saveData(number,result)
        if number==0,folder=fullfile(outputDirectory,'phase_00');mkdir(folder);
        else,folder=fullfile(outputDirectory,sprintf('phase_%02d',number));end
        save(fullfile(folder,'phase_results.mat'),'result','-v7.3');
        % Full JSON for data-only late-phase records; legacy objects stay in MAT.
        if number>=11
            writeJson(fullfile(folder,'phase_summary.json'),result);
        end
        metadata=struct('phase',number,'execution','EXECUTED','scientificValidation','NOT_ESTABLISHED', ...
            'provenance','CONDITIONAL_MODEL_OR_SYNTHETIC_FIXTURE','matlabVersion',version);
        writeJson(fullfile(folder,'execution.json'),metadata);
    end
    function persist()
        writeJson(fullfile(outputDirectory,'phase18_report.json'),report);
        if ~isempty(report.phases),writetable(struct2table(report.phases),fullfile(outputDirectory,'phase_status.csv'));end
    end
    function writeJson(filename,data)
        temp=[filename,'.tmp'];fid=fopen(temp,'w');assert(fid>=0,'shc:Output','Cannot create report.');
        close=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(data,PrettyPrint=true));clear close;
        movefile(temp,filename,'f');
    end
end
