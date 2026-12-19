function report=runArchitectureFRegressions(projectRoot,output)
% Existing suites, new output only. Synthetic tests are not experiments.
arguments
    projectRoot (1,1) string
    output (1,1) string
end
assert(~isfolder(output),'af:Overwrite','Refusing historical-output replacement.');mkdir(output);
original=path;restore=onCleanup(@()path(original)); %#ok<NASGU>
base=fullfile(projectRoot,'models','analytical-v1','engineering_enhancement');
addpath(fullfile(base,'framework'));setupFramework();
paths={fullfile(base,'framework','tests'),fullfile(base,'priority_validation','audit','testIndependentMechanics.m'), ...
    fullfile(base,'phase11_calibration','versions','v20261106_01','testPhase11Weibull.m'), ...
    fullfile(base,'phases12_18','v20261106_01','testPhase12To18.m')};
labels={'framework','independent_mechanics','phase11_synthetic_calibration','phases12_18_synthetic_evidence_gates'};
rows=repmat(struct('suite','','total',0,'passed',0,'failed',0,'incomplete',0),1,numel(paths));raw=cell(1,numel(paths));
for k=1:numel(paths)
    result=runtests(paths{k});raw{k}=result;
    rows(k)=struct('suite',labels{k},'total',numel(result),'passed',sum([result.Passed]),'failed',sum([result.Failed]),'incomplete',sum([result.Incomplete])); %#ok<AGROW>
    writetable(table(result),fullfile(output,[labels{k},'.csv']));
end
save(fullfile(output,'raw_test_objects.mat'),'raw');
report=struct('execution_id','architecture_f_20261108_01','observed_at_utc',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
    'matlab_version',version,'input_configuration','Existing unchanged source and test fixtures; no target calibration', ...
    'suites',rows,'passed',all([rows.failed]==0)&all([rows.incomplete]==0),'physical_validation','NOT_ESTABLISHED');
file=fopen(fullfile(output,'report.json'),'w');assert(file>0);clean=onCleanup(@()fclose(file));
fwrite(file,jsonencode(report,PrettyPrint=true),'char');clear clean;
assert(report.passed,'af:Regression','Existing regression suite failed; inspect raw records.');
end
