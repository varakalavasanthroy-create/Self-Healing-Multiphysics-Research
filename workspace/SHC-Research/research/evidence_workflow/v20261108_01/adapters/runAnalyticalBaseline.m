function report=runAnalyticalBaseline(projectRoot,output,executionId)
%RUNANALYTICALBASELINE Fixed conditional spherical capsule baseline BEFORE FEA.
% Reuses existing verified mechanics. SI units; no experimental inputs claimed.
    arguments
        projectRoot (1,1) string
        output (1,1) string
        executionId (1,1) string
    end
    assert(~isfolder(output),'evidence:Overwrite','Refusing existing analytical output.');mkdir(output);
    original=path;restore=onCleanup(@()path(original)); %#ok<NASGU>
    addpath(fullfile(projectRoot,'models','analytical-v1','engineering_enhancement','framework'));
    setupFramework();addpath(fileparts(mfilename('fullpath')));
    c=jsondecode(fileread(fullfile(projectRoot,'research','engineering','v20261106_01','ansys','verification_parameters.json')));
    cfg=ProjectConfig();
    assert(cfg.capsuleInnerRadius==c.inner_radius_m && cfg.capsuleOuterRadius==c.outer_radius_m ...
        && cfg.matrixE==c.matrix_E_Pa && cfg.shellE==c.shell_E_Pa && cfg.matrixNu==c.matrix_nu ...
        && cfg.shellNu==c.shell_nu && cfg.coreBulkModulus==c.core_bulk_Pa,'evidence:Configuration','Fixture/kernel parameter mismatch.');
    a=c.inner_radius_m;b=c.outer_radius_m;
    assert(0<a && a<b,'evidence:Geometry','Require 0<a<b.');
    core=4*pi*a^3/3;shell=4*pi*(b^3-a^3)/3;outer=4*pi*b^3/3;
    assert(abs(core+shell-outer)<=64*eps(outer),'evidence:Volume','Spherical volume additivity failed.');
    r=(a+b)/2;theta=linspace(0,pi/2,33).';points=[r*sin(theta),zeros(size(theta)),r*cos(theta)];
    p=c.KI_reference_Pa_sqrt_m/sqrt(2*pi*c.standoff_m);Sigma=diag([p,p,2*c.matrix_nu*p]);
    result=shm.mechanics.threeRegionCapsule(Sigma,points,cfg,Interfaces=true);
    doubled=shm.mechanics.threeRegionCapsule(2*Sigma,points,cfg,Interfaces=false);
    zero=shm.mechanics.threeRegionCapsule(zeros(3),points,cfg,Interfaces=false);
    linearStress=norm(doubled.stress(:)-2*result.stress(:))/norm(result.stress(:));
    linearDisplacement=norm(doubled.displacement(:)-2*result.displacement(:))/norm(result.displacement(:));
    assert(linearStress<1e-10 && linearDisplacement<1e-10,'evidence:Linearity','Elastic tensor/displacement linearity failed.');
    assert(all(isfinite(result.stress(:))) && all(isfinite(result.displacement(:))),'evidence:Finite','Nonfinite baseline.');
    assert(all(zero.stress(:)==0) && all(zero.displacement(:)==0) && zero.corePressure==0,'evidence:ZeroLoad','Zero-load response not zero.');
    assert(result.outer.tractionResidual<1e-8 && result.outer.displacementResidual<1e-8 ...
        && result.inner.tractionResidual<1e-8 && result.inner.liquidVolumeResidual<1e-8,'evidence:Interfaces','Interface/pressure closure failed.');
    invalidRejected=false;
    try
        shm.mechanics.threeRegionCapsule(Sigma,[b*1.01,0,0],cfg,Interfaces=false);
    catch exception
        invalidRejected=strcmp(exception.identifier,'shm:Region');
    end
    assert(invalidRejected,'evidence:RegionGuard','Shell query outside wall must be rejected.');
    invalidWallRejected=false;
    badcfg=struct('capsuleInnerRadius',b,'capsuleOuterRadius',b);
    try
        shm.mechanics.threeRegionCapsule(Sigma,points,badcfg,Interfaces=false);
    catch exception
        invalidWallRejected=strcmp(exception.identifier,'shm:Geometry');
    end
    assert(invalidWallRejected,'evidence:WallGuard','Zero-thickness wall must be rejected.');
    report=struct('execution_id',executionId,'executed_at_utc',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'matlab_version',version,'configuration',c,'units','SI: m, Pa, m3', ...
        'input_status','ASSUMED VERIFICATION FIXTURE; NOT MEASURED TARGET PROPERTIES', ...
        'core_volume_m3',core,'shell_volume_m3',shell,'outer_volume_m3',outer, ...
        'wall_ratio',1-a/b,'remote_stress_Pa',Sigma,'core_gauge_pressure_Pa',result.corePressure, ...
        'core_volumetric_strain',result.coreVolumetricStrain,'stress_linearity_error',linearStress, ...
        'displacement_linearity_error',linearDisplacement,'outer_traction_residual',result.outer.tractionResidual, ...
        'outer_displacement_residual',result.outer.displacementResidual,'inner_traction_residual',result.inner.tractionResidual, ...
        'liquid_volume_residual',result.inner.liquidVolumeResidual,'invalid_region_rejected',invalidRejected, ...
        'invalid_wall_rejected',invalidWallRejected, ...
        'checks_passed',true,'physical_validation','NOT_COMPLETED','assumptions',result.assumptions, ...
        'cavitation','UNASSESSED: gauge pressure reference and initial absolute pressure unavailable');
    fields=table(points(:,1),points(:,3),result.displacement(1,:).',result.displacement(3,:).', ...
        reshape(result.stress(1,1,:),[],1),reshape(result.stress(3,3,:),[],1), ...
        'VariableNames',{'x_m','z_m','ux_m','uz_m','sxx_Pa','szz_Pa'});
    writetable(fields,fullfile(output,'baseline_query_fields.csv'));
    fid=fopen(fullfile(output,'analytical_baseline.json'),'w');assert(fid>=0,'evidence:Output','Cannot open output.');
    cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true)); %#ok<NASGU>
end
