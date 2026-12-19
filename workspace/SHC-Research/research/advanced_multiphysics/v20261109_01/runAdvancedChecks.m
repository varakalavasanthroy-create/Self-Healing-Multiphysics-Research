function report=runAdvancedChecks(root,package,output,compare)
% Fixed isotropic leading-field verification, SI. No target fracture law.
assert(~isfolder(output),'advanced:Overwrite','Refusing prior output');mkdir(output);
old=path;restore=onCleanup(@()path(old)); %#ok<NASGU>
report=struct('execution_id','advanced_multiphysics_v20261109_01','matlab_version',version,...
 'utc',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")),...
 'physical_validation','NOT_ESTABLISHED','input_configuration','Existing uncalibrated SI verification fixture');
D=180e-6;t=1.8e-6;vf=.1;L=D*(pi/(6*vf))^(1/3);
assert(abs(pi*D^3/(6*L^3)-vf)<1e-14);
assert(abs(((D-2*t)/D)^3-.98^3)<1e-14);
assert(abs(L*1e6-312.563824720683)<1e-8);
report.geometry=struct('D_m',D,'t_m',t,'L_m',L,'vf',vf,'core_fraction',(1-2*t/D)^3);
addpath(fullfile(root,'research','evidence_workflow','v20261108_01','adapters'));
if ~compare
    report.shell=runAnalyticalBaseline(root,fullfile(output,'shell_baseline'),'advanced_multiphysics_v20261109_01');
    addpath(fullfile(root,'matlab'));reg=fullfile(output,'regression');mkdir(reg);
    report.regression=runImportedVerification(root,reg,false,true);
else
    runs=jsondecode(fileread(fullfile(package,'structural_cases.json')));rows=struct([]);
    for i=1:numel(runs)
        folder=string(runs(i).folder);meta=jsondecode(fileread(fullfile(folder,'manifest.json')));
        F=readtable(fullfile(folder,'fracture.csv'));K=reshape(meta.K_Pa_sqrt_m,1,[]);E=meta.E_Pa;nu=meta.nu;
        tip=unique(F.tip_node);z=zeros(size(tip));
        for j=1:numel(tip),point=meta.nodes.(sprintf('x%d',tip(j)));z(j)=point(3);end
        [~,j]=min(abs(z));sel=F.tip_node==tip(j)&F.contour>=3&F.contour<=6;
        assert(sum(sel)==4,'advanced:Contour','Expected four central contours');
        A=F{sel,3:5};kmean=mean(A,1);J=mean(F.J_J_m2(sel));mu=E/(2*(1+nu));ep=E/(1-nu^2);
        G=(K(1)^2+K(2)^2)/ep+K(3)^2/(2*mu);ref=max(abs(K));
        R=readtable(fullfile(folder,'reactions.csv'));reaction=R{:,2:4};balance=norm(sum(reaction,1))/sum(vecnorm(reaction,2,2));
        row=struct('case_name',runs(i).name,'family',runs(i).family,'mesh_level',runs(i).level,...
          'KI_reference',K(1),'KII_reference',K(2),'KIII_reference',K(3),'KI_FE',kmean(1),'KII_FE',kmean(2),'KIII_FE',kmean(3),...
          'K_max_normalized_error',max(abs(kmean-K))/ref,'K_contour_spread',max(max(A)-min(A))/ref,...
          'G_reference_J_m2',G,'J_FE_J_m2',J,'J_relative_error',abs(J-G)/G,...
          'reaction_balance',balance,'K_J_consistency',abs((sum(kmean(1:2).^2)/ep+kmean(3)^2/(2*mu))-J)/G);
        assert(all(isfinite([row.KI_FE,row.KII_FE,row.KIII_FE,J,balance])),'advanced:Finite','Nonfinite results');
        rows=[rows;row]; %#ok<AGROW>
    end
    writetable(struct2table(rows),fullfile(output,'matlab_fracture_comparison.csv'));
    report.fracture=rows;
    shellFolders={fullfile(package,'mechanical','shell_0'),fullfile(package,'mechanical','shell_1'),fullfile(package,'mechanical','shell_2')};
    report.shell=compareCapsuleMeshes(root,shellFolders,fullfile(output,'shell_comparison'),'advanced_multiphysics_v20261109_01');
    report.inherited_5percent_fracture_gate=all([rows.K_max_normalized_error]<=.05 & [rows.J_relative_error]<=.05 & [rows.K_contour_spread]<=.05);
    report.reaction_balance_diagnostic_max=max([rows.reaction_balance]);
    assert(report.inherited_5percent_fracture_gate,'advanced:InheritedGate','Existing numerical criterion failed');
end
fid=fopen(fullfile(output,'checks.json'),'w');assert(fid>=0);closer=onCleanup(@()fclose(fid)); %#ok<NASGU>
fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
end
