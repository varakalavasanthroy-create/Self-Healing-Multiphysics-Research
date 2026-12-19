function report=runPhase11Verification()
%RUNPHASE11VERIFICATION New inference software fixtures plus frozen regressions.
    here=fileparts(mfilename('fullpath'));base=fileparts(fileparts(fileparts(here)));
    addpath(fullfile(base,'framework'));setupFramework();addpath(here);
    out=fullfile(here,'executions',['exec_',char(java.util.UUID.randomUUID())]);mkdir(out);
    extra=runtests(fullfile(here,'testPhase11Weibull.m'));
    report.newEstimator=shm.recordTests(extra,'phase11_estimator',out);
    old=runtests(fullfile(base,'framework','tests'));
    report.framework=shm.recordTests(old,'frozen_framework',out);
    independent=runtests(fullfile(base,'priority_validation','audit','testIndependentMechanics.m'));
    report.independent=shm.recordTests(independent,'frozen_independent',out);
    report.outputDirectory=out;report.targetCalibration='NOT_STARTED';
    report.status='FAILED';
    if all([extra.Passed])&&all([old.Passed])&&all([independent.Passed]),report.status='PASSED';end
    report.matlabVersion=version;
    fid=fopen(fullfile(out,'execution.json'),'w');closer=onCleanup(@()fclose(fid));
    fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));clear closer
    save(fullfile(out,'test_objects.mat'),'extra','old','independent');
    assert(strcmp(report.status,'PASSED'),'phase11:Verification','A failed test blocks downstream acceptance.');
    % Independent cross-language oracle: a small mixed-censor nonuniform field.
    ids=["a";"b";"c"];event=["exact";"right";"interval"];
    lo=[2;3;1];hi=[2;Inf;2];ref=ones(3,1);
    stresses=repmat({[1e6;2e6]},3,1);weights=repmat({[1e-15;3e-15]},3,1);
    observations=table(ids,event,lo,hi,ref,stresses,weights,'VariableNames', ...
        {'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'});
    data=struct('observations',observations,'provenance','SYNTHETIC_TEST_ONLY','role','calibration');
    oracle=WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=2e-15,InitialScalePa=4e6,InitialShape=3,Fit=false);
    oracle.input=table2struct(observations);oracle.note='SYNTHETIC_TEST_ONLY; no material observations';
    fid=fopen(fullfile(out,'likelihood_oracle.json'),'w');closer=onCleanup(@()fclose(fid));
    fprintf(fid,'%s',jsonencode(oracle,PrettyPrint=true));clear closer
    disp(report);
end
