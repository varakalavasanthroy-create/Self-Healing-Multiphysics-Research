function geometry_a_intact_comparison(output)
% Compare the saved intact, locally uniform, Geometry A elasticity benchmark.
% A fresh output directory can be supplied for reproducibility.
    here = fileparts(mfilename('fullpath'));
    if nargin == 0, output = here; end
    root = fileparts(fileparts(fileparts(here)));
    originalPath = path;
    restorePath = onCleanup(@()path(originalPath));
    addpath(fullfile(root,'models','analytical-v1','engineering_enhancement','framework'));
    setupFramework();
    cfg = ProjectConfig();

    folder = fullfile(root,'research','engineering','v20261106_01','raw_solver','cap_40_2_I_0a2bd97b');
    execution = jsondecode(fileread(fullfile(folder,'execution.json')));
    c = execution.configuration;
    assert(abs(cfg.capsuleInnerRadius-c.inner_radius_m)<1e-15 && ...
        abs(cfg.capsuleOuterRadius-c.outer_radius_m)<1e-15 && ...
        cfg.matrixE==c.matrix_E_Pa && cfg.shellE==c.shell_E_Pa && ...
        cfg.matrixNu==c.matrix_nu && cfg.shellNu==c.shell_nu && ...
        cfg.coreBulkModulus==c.core_bulk_Pa && ...
        abs(cfg.crackTipDistance-c.standoff_m)<1e-15 && ...
        abs(cfg.stressIntensity-c.KI_reference_Pa_sqrt_m)<1e-6);

    outputNames = ["GEOMETRY_A_MATLAB_ANGULAR_STRESSES.csv", ...
        "MATLAB_ANSYS_MATCHED_COMPARISON.csv","GEOMETRY_A_COMPARISON_METRICS.json"];
    outputs = fullfile(output,outputNames);
    assert(isfolder(output) && ~any(isfile(outputs)), ...
        'geometryA:ExistingOutput','Use an existing directory without comparison outputs.');

    near = crackTipShellStress(cfg,Loading="crack tip",Core="liquid");
    remote = crackTipShellStress(cfg,Loading="remote",Core="liquid");
    assert(abs(near.maxPrincipal/1e6-16.8009)<=5e-4);
    assert(abs(remote.maxPrincipal/1e6-5.5829)<=5e-4);
    assert(abs(near.C2/1e6-.4960)<=5e-4 && abs(remote.C2/1e6+.4188)<=5e-4);
    angular = [surfaceTrace(near,"virtual_Mode_I_uniform","+z",1,"inner"); ...
        surfaceTrace(near,"virtual_Mode_I_uniform","+z",numel(near.radius),"outer"); ...
        surfaceTrace(remote,"remote_3_MPa_uniaxial","+y",1,"inner"); ...
        surfaceTrace(remote,"remote_3_MPa_uniaxial","+y",numel(remote.radius),"outer")];

    q = readtable(fullfile(folder,'matched_queries.csv'));
    p = c.KI_reference_Pa_sqrt_m/sqrt(2*pi*c.standoff_m);
    incident = diag([p,p,2*c.matrix_nu*p]);
    a = shm.mechanics.threeRegionCapsule(incident,[q.x_m,zeros(height(q),1),q.z_m],cfg,Interfaces=false);
    node = q.kind==1;
    element = q.kind==2;
    assert(sum(node)==1241 && sum(element)==384 && all(node|element));
    feDisp = [q.ux_m(node),q.uz_m(node)];
    matDisp = a.displacement([1,3],node).';
    feStress = [q.sxx_Pa(element),q.syy_Pa(element),q.szz_Pa(element),q.sxz_Pa(element)];
    matStress = [reshape(a.stress(1,1,element),[],1),reshape(a.stress(2,2,element),[],1), ...
        reshape(a.stress(3,3,element),[],1),reshape(a.stress(1,3,element),[],1)];
    radius = hypot(q.x_m,q.z_m);
    theta = mod(atan2d(q.x_m,q.z_m),360);
    kind = strings(height(q),1);
    kind(node) = "shell_nodal_displacement";
    kind(element) = "shell_element_mean_vs_point_stress";
    matched = table(kind,q.id,q.x_m,q.z_m,radius,theta, ...
        VariableNames=["sample_type","native_id","x_m","z_m","radius_m","theta_deg"]);
    matched = appendValues(matched,node,"ansys",["ux_m","uz_m"],feDisp);
    matched = appendValues(matched,node,"matlab",["ux_m","uz_m"],matDisp);
    components = ["sxx_Pa","syy_Pa","szz_Pa","sxz_Pa"];
    matched = appendValues(matched,element,"ansys",components,feStress);
    matched = appendValues(matched,element,"matlab",components,matStress);
    components = ["srr_Pa","stt_Pa","spp_Pa","srt_Pa","max_principal_Pa"];
    matched = appendValues(matched,element,"ansys",components, ...
        sphericalStress(feStress,q.x_m(element),q.z_m(element)));
    matched = appendValues(matched,element,"matlab",components, ...
        sphericalStress(matStress,q.x_m(element),q.z_m(element)));

    closure = readtable(fullfile(folder,'liquid_closure.csv'));
    balance = readtable(fullfile(folder,'liquid_residual.csv'));
    weights = [1,1,1,sqrt(2)];
    metrics = struct('MATLAB_version',version,'executed_UTC', ...
        char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'ANSYS_execution_id',execution.execution_id,'ANSYS_configuration',c, ...
        'ANSYS_new_solve_count',0,'ANSYS_saved_node_count',sum(node), ...
        'ANSYS_saved_element_count',sum(element),'incident_tensor_Pa',incident, ...
        'virtual_mode_I',peakSummary(near),'uniform_remote',peakSummary(remote), ...
        'node_displacement_relative_L2',norm(feDisp-matDisp,'fro')/norm(matDisp,'fro'), ...
        'element_stress_relative_RMS',norm((feStress-matStress).*weights,'fro')/norm(matStress.*weights,'fro'), ...
        'MATLAB_cavity_gauge_pressure_Pa',a.corePressure, ...
        'ANSYS_cavity_gauge_pressure_Pa',closure{1,3}, ...
        'cavity_pressure_relative_difference',abs(closure{1,3}-a.corePressure)/abs(a.corePressure), ...
        'native_cavity_closure_residual_Pa',abs(balance{1,3}), ...
        'legacy_capsule_limits',[.01,.02,.005]);
    assert(metrics.node_displacement_relative_L2<=metrics.legacy_capsule_limits(1) && ...
        metrics.element_stress_relative_RMS<=metrics.legacy_capsule_limits(2) && ...
        metrics.cavity_pressure_relative_difference<=metrics.legacy_capsule_limits(3), ...
        'geometryA:LegacyLimit','Historical scope limits were exceeded.');

    writetable(angular,outputs(1));
    writetable(matched,outputs(2));
    f = fopen(outputs(3),'w');
    assert(f>=0,'geometryA:Output','Cannot write comparison metrics.');
    closeFile = onCleanup(@()fclose(f));
    fprintf(f,'%s\n',jsonencode(metrics,PrettyPrint=true));
    disp(metrics);
end

function s = peakSummary(result)
    s = struct('max_principal_Pa',result.maxPrincipal,'radius_m',result.peakRadius, ...
        'theta_deg',result.peakThetaDeg,'srr_Pa',result.sigmaRRAtPeak, ...
        'stt_Pa',result.sigmaTTAtPeak,'spp_Pa',result.sigmaPPAtPeak, ...
        'srt_Pa',result.sigmaRTAtPeak,'C2_Pa',result.C2,'cavity_gauge_pressure_Pa',result.corePressure);
end

function trace = surfaceTrace(result,loadCase,axis,radialIndex,surface)
    n = numel(result.theta);
    field = result.field;
    trace = table(repmat(loadCase,n,1),repmat(axis,n,1),repmat(surface,n,1), ...
        repmat(result.radius(radialIndex),n,1),rad2deg(result.theta(:)), ...
        field.sigmaRR(radialIndex,:).',field.sigmaTT(radialIndex,:).', ...
        field.sigmaPP(radialIndex,:).',field.sigmaRT(radialIndex,:).', ...
        field.maxPrincipal(radialIndex,:).', ...
        VariableNames=["load_case","angular_axis","surface","radius_m","theta_deg", ...
        "srr_Pa","stt_Pa","spp_Pa","srt_Pa","max_principal_Pa"]);
end

function out = appendValues(out,select,source,components,values)
    for i = 1:numel(components)
        col = NaN(height(out),1);
        col(select) = values(:,i);
        out.(source+"_"+components(i)) = col;
    end
end

function values = sphericalStress(stress,x,z)
    r = hypot(x,z);
    s = x./r;
    c = z./r;
    xx = stress(:,1);
    yy = stress(:,2);
    zz = stress(:,3);
    xz = stress(:,4);
    rr = xx.*s.^2+zz.*c.^2+2*xz.*s.*c;
    tt = xx.*c.^2+zz.*s.^2-2*xz.*s.*c;
    rt = (xx-zz).*s.*c+xz.*(c.^2-s.^2);
    maxPrincipal = max(yy,(rr+tt)/2+hypot((rr-tt)/2,rt));
    values = [rr,tt,yy,rt,maxPrincipal];
end
