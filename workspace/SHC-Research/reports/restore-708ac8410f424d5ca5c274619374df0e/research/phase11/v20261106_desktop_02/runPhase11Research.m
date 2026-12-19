function report=runPhase11Research(projectRoot,package,output)
%RUNPHASE11RESEARCH Separate phase gate; no later calibration/optimization.
    original=path; restore=onCleanup(@()path(original));
    meta=jsondecode(fileread(fullfile(package,'RUN_CONTEXT.json')));
    report=struct('executionId',meta.execution_id,'executedAtUTC', ...
        char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'matlabVersion',version,'configuration',meta.input_configuration,'status','RUNNING', ...
        'targetIdentification','OPEN','phase12Entry','NOT_MET','scientificValidation','NOT_ESTABLISHED');
    try
        addpath(fullfile(projectRoot,'matlab'));
        regression=fullfile(output,'desktop_portable_regression');mkdir(regression);
        report.desktopRegression=runImportedVerification(projectRoot,regression,false,true);
        addpath(package,'-begin');
        assert(strcmp(which('WEIBULL_PARAMETER_ESTIMATION'),fullfile(package,'WEIBULL_PARAMETER_ESTIMATION.m')), ...
            'phase11:Path','Estimator must resolve to the byte-preserved phase package.');
        a=runtests(fullfile(package,'testPhase11Weibull.m'));
        b=runtests(fullfile(package,'testPhase11Planning.m'));
        framework=fullfile(projectRoot,'models','analytical-v1','engineering_enhancement','framework');addpath(framework);
        report.inference=shm.recordTests(a,'phase11_inference',output);
        report.planning=shm.recordTests(b,'phase11_planning',output);
        assert(~isempty(a)&&~isempty(b)&&all([a.Passed])&&all([b.Passed])&& ...
            ~any([a.Incomplete])&&~any([b.Incomplete]),'phase11:Verification','Phase11 checks failed.');
        exportSyntheticFitFixture(output);
        p=phase11PlanningStudy();writetable(p.table,fullfile(output,'illustrative_sample_planning.csv'));
        save(fullfile(output,'planning_state.mat'),'p');
        write('sample_planning.json',p);
        % Independent checker receives the actual likelihood outputs.
        observations=table(["exact";"right";"interval"],["exact";"right";"interval"], ...
            [2;3;1],[2;Inf;2],ones(3,1),repmat({[1e6;2e6]},3,1),repmat({[1e-15;3e-15]},3,1), ...
            VariableNames={'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'});
        data=struct('observations',observations,'role','calibration','provenance','SYNTHETIC_TEST_ONLY');
        oracle=WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=1e-15,InitialScalePa=4e6,InitialShape=3,Fit=false);
        write('likelihood_oracle.json',struct('logContributions',oracle.logContributions,'logLikelihood',oracle.logLikelihood, ...
            'sigma0_Pa',4e6,'m',3,'fixedV0_m3',1e-15,'input',table2struct(observations), ...
            'provenance','SYNTHETIC_TEST_ONLY'));
        report.status='SOFTWARE_CHECKS_PASSED_PREPARATION_ONLY';
    catch problem
        report.status='FAILED';report.error=struct('identifier',problem.identifier,'message',problem.message);
        write('execution.json',report);rethrow(problem);
    end
    write('execution.json',report);
    function write(name,data)
        fid=fopen(fullfile(output,name),'w');assert(fid>=0,'phase11:Output','Cannot write output.');
        cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(data,PrettyPrint=true));
    end
end
