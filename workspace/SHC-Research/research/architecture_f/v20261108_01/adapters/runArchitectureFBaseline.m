function runArchitectureFBaseline(inputFile, outputFolder)
% Fixed approved elastic limiting case; never evaluates supplied source code.
arguments
    inputFile (1,:) char
    outputFolder (1,:) char
end
assert(~isfolder(outputFolder),'SHC:Preserve','Refuse to overwrite an output');
c=jsondecode(fileread(inputFile));
assert(strcmp(c.template_id,'cubic_homogeneous_patch_v1'),'SHC:Template','Unknown law');
g=architectureFGeometry(c.geometry.diameter_m,c.geometry.shell_thickness_m,c.geometry.capsule_volume_fraction);
E=c.elastic.modulus_pa;nu=c.elastic.poisson_ratio;e=c.elastic.axial_strain;
assert(isfinite(E)&&E>0&&nu>0&&nu<.49&&isfinite(e)&&e>0&&e<=1e-3,'SHC:Inputs','Invalid elastic fixture');
mu=E/(2*(1+nu));lambda=E*nu/((1+nu)*(1-2*nu));
strain=diag([e,-nu*e,-nu*e]);stress=2*mu*strain+lambda*trace(strain)*eye(3);
expected=struct('strain',strain,'stress_pa',stress,'reaction_right_x_n',stress(1,1)*g.cell_side_m^2,...
    'strain_energy_j',.5*sum(stress.*strain,'all')*g.cell_volume_m3);
testResults=runtests(fullfile(fileparts(mfilename('fullpath')),'testArchitectureFGeometry.m'));
assert(all([testResults.Passed]),'SHC:Tests','MATLAB geometry tests failed');
assert(norm(stress-diag([E*e,0,0]),'fro')/(E*e)<1e-13,'SHC:Hooke','Independent Hooke calculation failed');
mkdir(outputFolder);
report=struct('execution_id',c.case_id,'date_utc',char(datetime('now','TimeZone','UTC')),...
    'matlab_version',version,'matlab_release',version('-release'),'configuration',c,...
    'geometry',g,'expected',expected,'tests_passed',sum([testResults.Passed]),'tests_total',numel(testResults),...
    'scope','Homogeneous elastic patch limit on capsule-partitioned cube. Synthetic numerical verification, not PMMA/DCPD calibration or physical validation.');
fid=fopen(fullfile(outputFolder,'matlab_baseline.json'),'w');assert(fid>=0,'SHC:Write','Cannot write new report');
cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
end
