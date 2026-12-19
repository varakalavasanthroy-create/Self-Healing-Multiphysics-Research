function runStage1(root)
here=fileparts(mfilename('fullpath'));addpath(here);
id=['run_' char(java.util.UUID.randomUUID)];out=fullfile(here,'..','executions',id);assert(~isfolder(out));mkdir(out);
report=struct('execution_id',id,'utc',char(datetime('now','TimeZone','UTC')),'version',version,'toolboxes',{ver},'status','RUNNING','physical_validation','PENDING_EXPERIMENTAL_EVIDENCE');
report.licenses=struct('MATLAB',license('test','MATLAB'),'PDE_Toolbox',license('test','PDE_Toolbox'),'Optimization_Toolbox',license('test','Optimization_Toolbox'));
try
 tests=run(testsuite(fullfile(here,'testStage1.m')));report.new_tests=table(tests);
 writetable(report.new_tests,fullfile(out,'new_tests.csv'));
 assert(all([tests.Passed]),'SHC:Gate','New tests failed');
 old=fullfile(root,'simulation_capsule_healing','v20261109_01','matlab_analytical');addpath(old);
 tests=run(testsuite(fullfile(old,'testCapillaryHealing.m')));writetable(table(tests),fullfile(out,'legacy_capillary_tests.csv'));assert(all([tests.Passed]),'SHC:Gate','Legacy capillary tests failed');
 % Run existing full portable baseline in its own unused output directory.
 reg=fullfile(out,'portable_regression');mkdir(reg);addpath(fullfile(root,'matlab'));
 report.regression=runImportedVerification(root,reg,false,true);
 files=dir(fullfile(here,'..','project','01_case_registry','cases','*.json'));records=struct([]);
 for k=1:numel(files)
  c=jsondecode(fileread(fullfile(files(k).folder,files(k).name)));p=c.crack.main;L=sum(vecnorm(diff(p),2,2));
  % Prescribed 2um aperture and assumed material fixture are separate from mechanical results.
  D=c.capsule.diameter_um*1e-6;th=c.capsule.thickness_um*1e-6;
  spherical=all(strcmp(string(c.capsule.shapes),'sphere'));
  V=NaN;if spherical,V=numel(c.capsule.shapes)*4*pi/3*(D/2-th)^3;end
  records(k).case_id=c.case_id;records(k).path_length_m=L;records(k).tortuosity=c.crack.tortuosity;
  records(k).spherical_core_volume_m3=V;records(k).structural_status='UNSUPPORTED_CASE_FIELDS_NOT_SOLVED';
  records(k).transport_status='NOT_EXECUTED_NO_MECHANICAL_APERTURE';
 end
 writetable(struct2table(records),fullfile(out,'case_geometry_results.csv'));
 o=finiteSlit([0 1e-6 1e-4 1 1e6],2e-6,1e-4,1e-3,.004,16000,1e12,1e-14);
 report.finite_slit_fixture=o;report.status='BENCHMARK_TESTS_PASSED_PRODUCTION_CASE_GATE_CLOSED';
catch e
 report.status='FAILED';report.error=getReport(e,'extended','hyperlinks','off');
 write();rethrow(e)
end
write();
 function write()
 fid=fopen(fullfile(out,'execution.json'),'w');clean=onCleanup(@()fclose(fid));fwrite(fid,jsonencode(report,PrettyPrint=true));
 end
end
