function report=runEngineeringChecks(projectRoot,package,output,regression)
%RUNENGINEERINGCHECKS Fresh regression and like-for-like FE comparison (SI).
    original=path; restore=onCleanup(@()path(original));
    meta=jsondecode(fileread(fullfile(package,'RUN_CONTEXT.json')));
    report=struct('executionId',meta.execution_id,'matlabVersion',version, ...
        'executedAtUTC',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'inputConfiguration',meta.input_configuration,'physicalValidation','NOT_COMPLETED');
    addpath(fullfile(projectRoot,'models','analytical-v1','engineering_enhancement','framework'));setupFramework();
    addpath(package);
    if regression
        addpath(fullfile(projectRoot,'matlab')); reg=fullfile(output,'regression');mkdir(reg);
        report.regression=runImportedVerification(projectRoot,reg,false,true);
    end
    results=runtests(fullfile(package,'testEngineeringUtilities.m'));
    report.utilities=shm.recordTests(results,'engineering_utilities',output);
    assert(all([results.Passed]) && ~any([results.Incomplete]),'eng:Tests','Utility checks failed.');
    report.independentOracle=struct('regime',flowRegimeAudit(970,.004,.032,.01,2e-6,969,9.81,"SI"), ...
        'delivery',validateDeliveryBalance(10e-15,8e-15,6e-15,5e-15,1e-15,"m3_reference"), ...
        'front',slitFrontBenchmark([0;1e-8;1],2e-6,1e-3,.01,1e-14,.004,.032,0,"SI_rad"));
    cases=dir(fullfile(package,'raw_solver','cap_*'));metrics=struct([]);
    cfg=ProjectConfig();
    for i=1:numel(cases)
        folder=fullfile(cases(i).folder,cases(i).name);query=fullfile(folder,'matched_queries.csv');
        if ~isfile(query),continue;end
        state=jsondecode(fileread(fullfile(folder,'execution.json')));c=state.configuration;
        assert(abs(cfg.capsuleInnerRadius-c.inner_radius_m)<1e-15 && abs(cfg.capsuleOuterRadius-c.outer_radius_m)<1e-15 ...
            && cfg.matrixE==c.matrix_E_Pa && cfg.shellE==c.shell_E_Pa && cfg.matrixNu==c.matrix_nu ...
            && cfg.shellNu==c.shell_nu && cfg.coreBulkModulus==c.core_bulk_Pa,'eng:Configuration','FE and analytic materials differ.');
        q=readtable(query);p=c.KI_reference_Pa_sqrt_m/sqrt(2*pi*c.standoff_m);
        Sigma=diag([p,p,2*c.matrix_nu*p]);
        a=shm.mechanics.threeRegionCapsule(Sigma,[q.x_m,zeros(height(q),1),q.z_m],cfg,Interfaces=false);
        select=q.kind==1;uFE=[q.ux_m(select),q.uz_m(select)];uA=a.displacement([1,3],select).';
        du=norm(uFE-uA,'fro')/norm(uA,'fro');
        select=q.kind==2;sFE=[q.sxx_Pa(select),q.syy_Pa(select),q.szz_Pa(select),q.sxz_Pa(select)];
        sA=[reshape(a.stress(1,1,select),[],1),reshape(a.stress(2,2,select),[],1), ...
            reshape(a.stress(3,3,select),[],1),reshape(a.stress(1,3,select),[],1)];
        w=[1,1,1,sqrt(2)];ds=norm((sFE-sA).*w,'fro')/norm(sA.*w,'fro');
        closure=readtable(fullfile(folder,'liquid_closure.csv'));
        balance=readtable(fullfile(folder,'liquid_residual.csv'));
        generator="legacy_v1_or_v2";if isfield(state,'generator_version'),generator=string(state.generator_version);end
        row=struct('caseName',cases(i).name,'generatorVersion',generator,'domainFactor',state.domain_factor,'meshLevel',state.mesh_level, ...
            'shellNodes',sum(q.kind==1),'shellElements',sum(q.kind==2),'displacementRelativeL2',du,'stressCentroidRelativeRMS',ds, ...
            'analyticCoreGaugePressure_Pa',a.corePressure,'FECoreGaugePressure_Pa',closure{1,3}, ...
            'pressureRelativeError',abs(closure{1,3}-a.corePressure)/abs(a.corePressure), ...
            'closureNormalizedResidual',abs(balance{1,3})/p,'FEStressTensorRMS_Pa',norm(sFE.*w,'fro')/sqrt(size(sFE,1)), ...
            'FEShellDisplacementRMS_m',norm(uFE,'fro')/sqrt(size(uFE,1)));
        assert(all(isfinite(cell2mat(struct2cell(rmfield(row,{'caseName','generatorVersion'}))))),'eng:Finite','Nonfinite comparison.');
        metrics=[metrics;row]; %#ok<AGROW>
        q.analytic_ux_m=a.displacement(1,:).';q.analytic_uz_m=a.displacement(3,:).';
        q.analytic_sxx_Pa=reshape(a.stress(1,1,:),[],1);q.analytic_syy_Pa=reshape(a.stress(2,2,:),[],1);
        q.analytic_szz_Pa=reshape(a.stress(3,3,:),[],1);q.analytic_sxz_Pa=reshape(a.stress(1,3,:),[],1);
        writetable(q,fullfile(output,[cases(i).name '_comparison.csv']));
    end
    if ~isempty(metrics),writetable(struct2table(metrics),fullfile(output,'capsule_comparisons.csv'));end
    report.capsuleComparisons=metrics;
    fid=fopen(fullfile(output,'engineering_checks.json'),'w');assert(fid>=0,'eng:Output','Cannot open output.');
    cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
end
