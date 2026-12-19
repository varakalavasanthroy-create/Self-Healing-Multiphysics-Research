function matlab_v04_reference()
% Independent volume integration and capillarity references on pinned inputs.
here = fileparts(mfilename('fullpath'));
root = fileparts(fileparts(here));
prior = fullfile(fileparts(here), 'WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03');
inputs = jsondecode(fileread(fullfile(here, 'MATLAB_INPUTS.json')));
addpath(fullfile(root, 'models', 'analytical-v1', 'engineering_enhancement', 'framework'));
setupFramework();
addpath(fullfile(root, 'multiphysics', 'v20261115_01', 'IMPROVED_MATLAB_FRAMEWORK'));
assert(~isfile(fullfile(here, 'MATLAB_V04_RESULTS.json')), 'Use a fresh evidence version');

rows = cell(numel(inputs.levels),1);
angle = linspace(0, pi, 13)';
radii = cat(1, inputs.levels.diameter_m)/2-cat(1, inputs.levels.thickness_m);
for j = 1:numel(inputs.levels)
    meta = inputs.levels(j);
    m = load(fullfile(root, meta.mesh), 'xyz', 'cavity_faces', 'cavity_b', 'volume_core', 'crack_pairs');
    data = readmatrix(fullfile(root, meta.native_displacement), NumHeaderLines=1);
    n = size(m.xyz,1);
    assert(size(data,1)==n+1 && isequal(data(:,1), (1:n+1)'));
    u = data(1:n,2:4);
    assert(all(isfinite(u), 'all'));
    X = double(m.xyz);
    faces = double(m.cavity_faces);
    A = cross(X(faces(:,2),:)-X(faces(:,1),:), X(faces(:,3),:)-X(faces(:,1),:), 2);
    signs = sign(sum(A.*X(faces(:,1),:),2));
    assert(all(signs~=0));
    assert(norm(sum(A.*signs,1))/sum(vecnorm(A,2,2))<1e-12);
    V0 = cavity_volume(X, faces, signs);
    V1 = cavity_volume(X+u, faces, signs);
    dV = V1-V0;
    dV1 = sum(m.cavity_b.*u, 'all');
    K = meta.core_bulk_Pa;
    % Both expressions are bookkeeping models of the uniform sealed liquid
    % volume response. Absolute pressure and cavitation need separate data.
    pLinear = -K*dV1/V0;
    pGeometry = -K*log1p(dV/V0);
    assert(abs(V0/double(m.volume_core)-1)<1e-11);
    shift = [1e-5, -2e-5, 3e-5];
    assert(abs(cavity_volume(X+shift, faces, signs)/V0-1)<1e-11);
    dilation = 1+2e-5;
    assert(abs(cavity_volume(X*dilation, faces, signs)/V0-dilation^3)<1e-11);
    assert(sign(pLinear)==sign(meta.native_pressure_Pa));
    pairs = double(m.crack_pairs);
    orientation = sign(mean(u(pairs(:,2),2)-u(pairs(:,1),2)));
    assert(orientation~=0);
    gap = orientation*(u(pairs(:,2),2)-u(pairs(:,1),2));
    assert(abs(max(gap)-meta.native_peak_crack_opening_m)<1e-13);
    % Ring averages of the three-dimensional deformed shell inner surface
    % are a readback of the native displacement field, not a shell BVP.
    id = unique(faces);
    rOld = vecnorm(X(id,:),2,2);
    rNew = vecnorm(X(id,:)+u(id,:),2,2);
    assert(max(abs(rOld-radii(j)))<radii(j)*.008);
    polar = acos(max(-1,min(1,X(id,2)./rOld)));
    rings = discretize(polar, angle);
    meanRadial = accumarray(rings, rNew-rOld, [numel(angle)-1 1], @mean, NaN);
    count = accumarray(rings, 1, [numel(angle)-1 1]);
    centers = (angle(1:end-1)+angle(2:end))/2*180/pi;
    writetable(table(centers,count,meanRadial), fullfile(here,sprintf('MATLAB_G01_L%d_INNER_SHELL.csv',meta.level)));

    nativePressure = sscanf(fileread(fullfile(root, meta.native_pressure)),'%f');
    assert(isscalar(nativePressure) && abs(meta.native_pressure_Pa-nativePressure)<1e-8);
    rows{j} = struct('level', meta.level, 'initial_volume_m3', V0, 'deformed_volume_m3', V1, ...
        'delta_volume_m3', dV, 'first_variation_volume_m3', dV1, ...
        'pressure_from_first_variation_Pa', pLinear, 'pressure_from_deformed_geometry_Pa', pGeometry, ...
        'native_pressure_Pa', nativePressure, 'pressure_relative_difference', (pLinear-nativePressure)/abs(nativePressure), ...
        'volume_based_inner_radius_change_m', (3*V1/(4*pi))^(1/3)-(3*V0/(4*pi))^(1/3), ...
        'native_crack_opening_m', max(gap), 'crack_opening_to_boundary_ratio', max(gap)/meta.boundary_opening_m, ...
        'sealed_liquid_energy_J', .5*K*dV1^2/V0, 'native_assembly_energy_J', meta.native_energy_J);
end
rows = vertcat(rows{:});
writetable(struct2table(rows), fullfile(here, 'MATLAB_G01_CAVITY_CHECK.csv'));

% Existing analytical shell functions supply a separate uncracked benchmark.
cfg = ProjectConfig();
meta = inputs.levels(1);
cfg.capsuleDiameter = meta.diameter_m;
cfg.shellThickness = meta.thickness_m;
cfg.coreBulkModulus = meta.core_bulk_Pa;
cfg.matrixE = meta.material.EX1;
cfg.matrixNu = meta.material.PRXY1;
cfg.shellE = meta.material.EX2;
cfg.shellNu = meta.material.PRXY2;
r = linspace(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,101)';
unit = shm.mechanics.threeRegionCapsule(eye(3)*1e6,[r,r*0,r*0],cfg,Core="liquid");
stressRR = squeeze(unit.stress(1,1,:));
shell = shm.mechanics.thickSpherePressure(r(1),r(end),r,unit.corePressure,-stressRR(end),cfg.shellE,cfg.shellNu);
assert(max(abs(shell.sigmaRR-stressRR))<1e-4);
writetable(table(r,shell.sigmaRR,shell.sigmaHoop,shell.radialDisplacement, ...
    VariableNames={'radius_m','radial_Pa','hoop_Pa','radial_displacement_m'}), ...
    fullfile(here,'MATLAB_UNCRACKED_SHELL_REFERENCE.csv'));

plan = jsondecode(fileread(fullfile(prior,'FRACTURE_3D_OPEN_REFERENCE','PREDECLARED_PLAN.json')));
native = readtable(fullfile(prior,'FRACTURE_3D_OPEN_REFERENCE','MATCHED_AREA_AND_ENERGY.csv'));
assert(height(native)==8);
select = native.n==max(native.n) & (abs(native.a_mm-.95)<1e-12 | abs(native.a_mm-1.05)<1e-12);
energies = sortrows(native(select,:), 'a_mm');
assert(height(energies)==2 && abs(diff(energies.area_m2)-2e-7)<1e-14);
G = -diff(energies.potential_J)/diff(energies.area_m2);
Eprime = plan.material.E_MPa*1e6/(1-plan.material.nu^2);
a = 1e-3;
sigmaRemote = plan.sigma_yy_MPa*1e6;
K1 = sigmaRemote*sqrt(pi*a);
Gref = K1^2/Eprime;
maxHomogeneousOpening = 4*sigmaRemote*a/Eprime;
assert(abs(G/Gref-1)<.002);

% A03 is a prescribed-open continuum. Its menisci are confined to necks.
% The planar circular-droplet scale is for an independent static benchmark.
flow = inputs.a03;
h = flow.aperture_m;
w = flow.width_m;
mu = flow.liquid_dynamic_viscosity_Pa_s;
sigma = flow.surface_tension_N_m;
theta = flow.contact_angle_rad;
rho = flow.liquid_density_kg_m3;
R = flow.radius_m;
dp = 2*sigma*cos(theta)/h;
Rneck = 12*mu*flow.neck_length_m/(w*h^3);
time = unique([linspace(0,30e-9,121), 15e-9, 16.5e-9, 9e-6])';
bound = finiteSlit(time,h,w,flow.crack_length_m,mu,dp,Rneck,flow.initial_volume_m3);
assert(abs(dp-3200)<1e-8 && abs(sigma/R-362.81179138322)<1e-8);
assert(all(diff(bound.filled_m3)>=0) && max(abs(bound.remaining_m3+bound.filled_m3-flow.initial_volume_m3))<1e-25);
tableFlow = table(time,bound.front_m,bound.filled_m3,bound.flow_m3_s, ...
    VariableNames={'time_s','conditional_front_m','conditional_filled_m3','conditional_flow_m3_s'});
writetable(tableFlow, fullfile(here,'MATLAB_A03_CONDITIONAL_SLIT.csv'));
atCheckpoint = find(time==flow.time_s,1);
assert(~isempty(atCheckpoint));
Uc = flow.max_speed_diagnostic_m_s;

result = struct('matlab_version',version,'regression_assertions','PASS', ...
    'G01_native_geometry_cavity_checks',rows, ...
    'uncracked_shell_reference',struct('scope','G01 radii and material constants, independent intact sphere under 1 MPa tensile mean stress', ...
    'core_pressure_Pa',unit.corePressure,'outer_radial_displacement_m',shell.radialDisplacement(end), ...
    'inner_hoop_stress_Pa',shell.sigmaHoop(1)), ...
    'homogeneous_open_reference', struct('scope','Global energy release, straight front, homogeneous plane-strain reference only', ...
    'native_G_J_m2',G,'analytical_G_J_m2',Gref,'relative_difference',abs(G/Gref-1), ...
    'analytical_K_Pa_sqrt_m',K1,'analytical_max_opening_m',maxHomogeneousOpening), ...
    'A03_analytical_scales', struct('scope','Ideal prewetted finite reservoir and parallel slit. Neither actual meniscus pressure nor a G01 hydraulic connection.', ...
     'neck_capillary_pressure_Pa',dp,'vent_capillary_pressure_Pa',2*sigma*cos(theta)/flow.vent_aperture_m, ...
     'independent_planar_droplet_jump_Pa',sigma/R,'neck_hydraulic_resistance_Pa_s_m3',Rneck, ...
     'flow_at_checkpoint_m3_s',bound.flow_m3_s(atCheckpoint),'ideal_front_at_checkpoint_m',bound.front_m(atCheckpoint), ...
     'ideal_filled_at_checkpoint_m3',bound.filled_m3(atCheckpoint),'stop_time_s',bound.stopTime_s, ...
     'capillary_inertial_time_neck_s',sqrt(rho*h^3/sigma),'capillary_viscous_time_neck_s',mu*h/sigma, ...
     'diagnostic_velocity_scope',flow.max_speed_scope,'capillary_number_at_native_reported_max',mu*Uc/sigma, ...
     'Reynolds_number_at_native_reported_max',rho*Uc*h/mu));
f = fopen(fullfile(here,'MATLAB_V04_RESULTS.json'),'w');
assert(f~=-1);
fileGuard = onCleanup(@()fclose(f));
fprintf(f,'%s',jsonencode(result,PrettyPrint=true));
disp(jsonencode(result));
end


function V = cavity_volume(xyz, faces, orientation)
% Degree-four triangle quadrature exactly integrates x dot (x_r cross x_s)
% for a quadratic parametric facet. Weights sum to reference area 1/2.
b1 = 0.445948490915965;
b2 = 0.091576213509771;
lambda = [unique(perms([1-2*b1,b1,b1]),'rows'); unique(perms([1-2*b2,b2,b2]),'rows')];
weights = [repmat(0.111690794839005,3,1); repmat(0.054975871827661,3,1)];
assert(abs(sum(weights)-.5)<1e-14);
V = 0;
for k = 1:size(lambda,1)
    l = lambda(k,1); r = lambda(k,2); s = lambda(k,3);
    N = [l*(2*l-1), r*(2*r-1), s*(2*s-1), 4*l*r, 4*r*s, 4*s*l];
    Nr = [-(4*l-1), 4*r-1, 0, 4*(l-r), 4*s, -4*s];
    Ns = [-(4*l-1), 0, 4*s-1, -4*r, 4*r, 4*(l-s)];
    pos = zeros(size(faces,1),3);
    dxr = pos;
    dxs = pos;
    for j = 1:6
        pos = pos+N(j)*xyz(faces(:,j),:);
        dxr = dxr+Nr(j)*xyz(faces(:,j),:);
        dxs = dxs+Ns(j)*xyz(faces(:,j),:);
    end
    V = V + weights(k)*sum(orientation.*sum(pos.*cross(dxr,dxs,2),2))/3;
end
end
