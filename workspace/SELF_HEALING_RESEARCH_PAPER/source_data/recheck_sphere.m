root='C:/Users/Admin/Desktop/vasanth_25mem4r27';
addpath(genpath(fullfile(root,'SHC-Research/imports/analytical-9e20085dd0f6/engineering_enhancement/corrected_model')));
cfg=ProjectConfig();r=crackTipShellStress(cfg);
disp(fieldnames(r));
out=fullfile(root,'SELF_HEALING_RESEARCH_PAPER/source_data');
save(fullfile(out,'sphere_recheck.mat'),'r','cfg');
fid=fopen(fullfile(out,'sphere_recheck.json'),'w');fprintf(fid,'%s',jsonencode(r));fclose(fid);
