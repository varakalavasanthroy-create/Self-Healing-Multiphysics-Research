function report=runLiteratureSupplyBaseline(output,caseId)
arguments
    output (1,1) string
    caseId (1,1) string
end
assert(~isfolder(output),'lit:Overwrite','Historical output exists.');mkdir(output);
here=fileparts(mfilename('fullpath'));old=path;cleanup=onCleanup(@()path(old));addpath(here);
tests=runtests(fullfile(here,'testLiteratureSupplyBaseline.m'));
writetable(table(tests),fullfile(output,'tests.csv'));save(fullfile(output,'raw_tests.mat'),'tests');
p=struct('unit_system','SI_m_Pa_s_rad','D',180e-6,'t',1.8e-6,'vf',0.1, ...
    'h',1e-6,'w',1e-3,'L',1e-2,'x0',100e-6,'mu',0.004,'gamma',0.032, ...
    'theta',pi/6,'reservoir',2e-13,'time',[0,0.1,1,100]);
result=literatureSupplyBaseline(p);
% Existing geometry working point retained as an ideal all-activated upper bound.
q=p;q.D=40.28e-6;q.t=2.38e-6;q.vf=1e12*(pi/6)*q.D^3;
workingPoint=literatureSupplyBaseline(q);
report=struct('case_id',caseId,'client_date',char(datetime('now',TimeZone='Asia/Kolkata',Format='yyyy-MM-dd')), ...
    'observed_at_utc',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
    'matlab_version',version,'tests_total',numel(tests),'tests_passed',sum([tests.Passed]), ...
    'tests_failed',sum([tests.Failed]),'inputs',p,'result',result,'provisional_geometry_inputs',q, ...
    'provisional_geometry_result',workingPoint,'passed',all([tests.Passed]),'physical_validation','NOT_ESTABLISHED');
f=fopen(fullfile(output,'result.json'),'w');assert(f>0);c=onCleanup(@()fclose(f));
fwrite(f,jsonencode(report,PrettyPrint=true),'char');clear c;
save(fullfile(output,'results.mat'),'report');
assert(report.passed,'lit:Tests','Some MATLAB checks failed; preserve output.');
end
