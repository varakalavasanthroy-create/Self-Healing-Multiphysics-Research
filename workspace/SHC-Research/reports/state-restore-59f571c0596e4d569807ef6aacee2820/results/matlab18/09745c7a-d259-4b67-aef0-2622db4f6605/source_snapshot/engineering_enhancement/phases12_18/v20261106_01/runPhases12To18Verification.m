function report=runPhases12To18Verification()
    here=fileparts(mfilename('fullpath'));base=fileparts(fileparts(here));
    addpath(fullfile(base,'framework'));setupFramework();
    addpath(fullfile(base,'phase11_calibration','versions','v20261106_01'));addpath(here);
    out=fullfile(here,'executions',['exec_',char(java.util.UUID.randomUUID())]);mkdir(out);
    extra=runtests(fullfile(here,'testPhase12To18.m'));
    old=runtests(fullfile(base,'framework','tests'));
    independent=runtests(fullfile(base,'priority_validation','audit','testIndependentMechanics.m'));
    inference=runtests(fullfile(base,'phase11_calibration','versions','v20261106_01','testPhase11Weibull.m'));
    report=struct('outputDirectory',out,'matlabVersion',version, ...
        'newTools',shm.recordTests(extra,'new_phase_tools',out), ...
        'framework',shm.recordTests(old,'frozen_framework',out), ...
        'independent',shm.recordTests(independent,'independent_mechanics',out), ...
        'phase11',shm.recordTests(inference,'prior_inference',out),'targetValidation','NOT_ESTABLISHED');
    report.status='FAILED';
    if all([extra.Passed])&&all([old.Passed])&&all([independent.Passed])&&all([inference.Passed]),report.status='PASSED';end
    fid=fopen(fullfile(out,'execution.json'),'w');c=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));clear c
    save(fullfile(out,'test_objects.mat'),'extra','old','independent','inference');
    disp(report);assert(strcmp(report.status,'PASSED'),'rd:Verification','One or more verification gates failed.');
end
