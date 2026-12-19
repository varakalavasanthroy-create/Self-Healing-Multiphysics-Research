function report=compareCapsuleMeshes(projectRoot,caseFolders,output,executionId)
%COMPARECAPSULEMESHES Like-for-like intact conditional cell comparison (SI).
% Reuses preserved threeRegionCapsule kernel, not a replacement material law.
% caseFolders: string array/cell of NEW case directories, sorted by level.
% output must be an unused directory. Does not rewrite historical evidence.
    arguments
        projectRoot (1,1) string
        caseFolders
        output (1,1) string
        executionId (1,1) string
    end
    assert(~isfolder(output),'evidence:Overwrite','Refusing existing comparison output.');
    mkdir(output);
    original=path;restore=onCleanup(@()path(original)); %#ok<NASGU>
    addpath(fullfile(projectRoot,'models','analytical-v1','engineering_enhancement','framework'));
    setupFramework();cfg=ProjectConfig();
    folders=string(caseFolders);metrics=struct([]);
    assert(numel(folders)==3,'evidence:Meshes','Exactly three reviewed mesh levels required.');
    for i=1:numel(folders)
        folder=folders(i);state=jsondecode(fileread(fullfile(folder,'execution.json')));
        assert(strcmp(state.status,'SOLVED_AND_EXTRACTED_AWAITING_MATLAB_COMPARISON'), ...
            'evidence:SolverState','Actual solve and DPF extraction required.');
        assert(state.dpf.nodes>0 && strcmp(state.dpf.status,'EXTRACTED'),'evidence:DPF','No DPF fields.');
        c=state.configuration;
        assert(abs(cfg.capsuleInnerRadius-c.inner_radius_m)<1e-15 && abs(cfg.capsuleOuterRadius-c.outer_radius_m)<1e-15 ...
            && cfg.matrixE==c.matrix_E_Pa && cfg.shellE==c.shell_E_Pa && cfg.matrixNu==c.matrix_nu ...
            && cfg.shellNu==c.shell_nu && cfg.coreBulkModulus==c.core_bulk_Pa,'evidence:Configuration','FE and analytic materials differ.');
        assert(state.mesh_level==i-1 && state.domain_factor==40,'evidence:MeshOrder','Expected levels 0,1,2 at factor 40.');
        q=readtable(fullfile(folder,'matched_queries.csv'));
        p=c.KI_reference_Pa_sqrt_m/sqrt(2*pi*c.standoff_m);Sigma=diag([p,p,2*c.matrix_nu*p]);
        a=shm.mechanics.threeRegionCapsule(Sigma,[q.x_m,zeros(height(q),1),q.z_m],cfg,Interfaces=false);
        select=q.kind==1;uFE=[q.ux_m(select),q.uz_m(select)];uA=a.displacement([1,3],select).';
        du=norm(uFE-uA,'fro')/norm(uA,'fro');
        select=q.kind==2;sFE=[q.sxx_Pa(select),q.syy_Pa(select),q.szz_Pa(select),q.sxz_Pa(select)];
        sA=[reshape(a.stress(1,1,select),[],1),reshape(a.stress(2,2,select),[],1), ...
            reshape(a.stress(3,3,select),[],1),reshape(a.stress(1,3,select),[],1)];
        w=[1,1,1,sqrt(2)];ds=norm((sFE-sA).*w,'fro')/norm(sA.*w,'fro');
        closure=readtable(fullfile(folder,'liquid_closure.csv'));balance=readtable(fullfile(folder,'liquid_residual.csv'));
        row=struct('caseFolder',char(folder),'meshLevel',state.mesh_level,'domainFactor',state.domain_factor, ...
            'shellNodes',sum(q.kind==1),'shellElements',sum(q.kind==2), ...
            'displacementRelativeL2',du,'stressCentroidRelativeRMS',ds, ...
            'analyticCoreGaugePressure_Pa',a.corePressure,'FECoreGaugePressure_Pa',closure{1,3}, ...
            'pressureRelativeError',abs(closure{1,3}-a.corePressure)/abs(a.corePressure), ...
            'closureNormalizedResidual',abs(balance{1,3})/p, ...
            'FEStressTensorRMS_Pa',norm(sFE.*w,'fro')/sqrt(size(sFE,1)), ...
            'FEShellDisplacementRMS_m',norm(uFE,'fro')/sqrt(size(uFE,1)));
        assert(all(isfinite(cell2mat(struct2cell(rmfield(row,'caseFolder'))))),'evidence:Finite','Nonfinite comparison.');
        metrics=[metrics;row]; %#ok<AGROW>
        q.analytic_ux_m=a.displacement(1,:).';q.analytic_uz_m=a.displacement(3,:).';
        q.analytic_sxx_Pa=reshape(a.stress(1,1,:),[],1);q.analytic_syy_Pa=reshape(a.stress(2,2,:),[],1);
        q.analytic_szz_Pa=reshape(a.stress(3,3,:),[],1);q.analytic_sxz_Pa=reshape(a.stress(1,3,:),[],1);
        writetable(q,fullfile(output,sprintf('mesh_%d_matched_comparison.csv',state.mesh_level)));
    end
    refinement=struct([]);
    for i=2:3
        previous=metrics(i-1);current=metrics(i);
        refinement=[refinement;struct('beforeLevel',i-2,'afterLevel',i-1, ...
            'pressureRelativeChange',abs(current.FECoreGaugePressure_Pa-previous.FECoreGaugePressure_Pa)/abs(current.FECoreGaugePressure_Pa), ...
            'displacementRMSRelativeChange',abs(current.FEShellDisplacementRMS_m-previous.FEShellDisplacementRMS_m)/current.FEShellDisplacementRMS_m, ...
            'stressRMSRelativeChange',abs(current.FEStressTensorRMS_Pa-previous.FEStressTensorRMS_Pa)/current.FEStressTensorRMS_Pa)]; %#ok<AGROW>
    end
    fine=metrics(3);last=refinement(2);
    comparisonGate=fine.pressureRelativeError<=.005 && fine.displacementRelativeL2<=.01 ...
        && fine.stressCentroidRelativeRMS<=.02 && fine.closureNormalizedResidual<=1e-8;
    meshGate=last.pressureRelativeChange<=.02 && last.displacementRMSRelativeChange<=.02 && last.stressRMSRelativeChange<=.02;
    report=struct('execution_id',executionId,'executed_at_utc',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'matlab_version',version,'configuration',c,'capsuleComparisons',metrics,'refinement',refinement, ...
        'analytical_comparison_gate',comparisonGate,'mesh_convergence_gate',meshGate, ...
        'physical_validation','NOT_COMPLETED','rupture_activation_gate','NOT_EVALUATED', ...
        'scope','Conditional intact, bonded, axisymmetric representative cell; finite-domain approximation to single spherical inclusion. Not periodic RVE, not crack-triggered rupture.');
    writetable(struct2table(metrics),fullfile(output,'capsule_comparisons.csv'));
    writetable(struct2table(refinement),fullfile(output,'mesh_convergence.csv'));
    fid=fopen(fullfile(output,'analytical_comparison.json'),'w');assert(fid>=0,'evidence:Output','Cannot open output.');
    cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true)); %#ok<NASGU>
    assert(comparisonGate && meshGate,'evidence:Acceptance','Numerical comparison/convergence acceptance failed; report retained.');
end
