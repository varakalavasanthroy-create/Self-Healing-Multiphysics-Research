function runCapillaryHealing(output)
% Immutable execution output folder, no historical result replacement.
assert(~isfolder(output),'SHC:OutputExists','Use a new output folder');mkdir(output);
results=runtests('testCapillaryHealing.m');
meta=struct('execution_id','capsule_healing_20261109_01','timestamp',char(datetime('now','TimeZone','UTC')),...
 'matlab_version',version,'classification','SYNTHETIC_BENCHMARK_NOT_TARGET_VALIDATION',...
 'passed',sum([results.Passed]),'failed',sum([results.Failed]),'incomplete',sum([results.Incomplete]));
f=fopen(fullfile(output,'tests.json'),'w');fwrite(f,jsonencode(meta,PrettyPrint=true));fclose(f);
assert(all([results.Passed]),'SHC:TestsFailed','MATLAB analytical tests failed');
t=linspace(0,5e-4,501)';x=capillaryFront(t,1e-5,1e-4,4e-4,.004,0,.032,pi/3);
xgas=capillaryFront(t,1e-5,1e-4,4e-4,.004,1.7894e-5,.032,pi/3);
writetable(table(t,x,xgas,'VariableNames',{'time_s','washburn_front_m','gas_corrected_front_m'}),fullfile(output,'analytical.csv'));
save(fullfile(output,'analytical.mat'),'t','x','xgas','meta');
end
