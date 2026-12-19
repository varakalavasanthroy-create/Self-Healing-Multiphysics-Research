function mode_i_reference()
% Run matched parameter checks, a homogeneous crack reference, and a
% conditional rigid slit bound. Saved results use SI units.
here=fileparts(mfilename('fullpath'));
root=fileparts(fileparts(here));
stage=fullfile(root,'multiphysics','v20261115_02');
base=fullfile(stage,'runs','G01_C01_M1','L0_A03');
cfgIn=jsondecode(fileread(fullfile(base,'input.json')));
geom=jsondecode(fileread(fullfile(stage,'meshes','L0','audit.json')));
addpath(fullfile(root,'models','analytical-v1','engineering_enhancement','framework'));
setupFramework();
addpath(fullfile(root,'multiphysics','v20261115_01','IMPROVED_MATLAB_FRAMEWORK'));
cfg=ProjectConfig();
cfg.capsuleDiameter=geom.diameter_m;
cfg.shellThickness=geom.thickness_m;
cfg.coreBulkModulus=cfgIn.core_bulk_Pa;
cfg.matrixE=3.4e9; cfg.matrixNu=.35;
cfg.shellE=3.12e9; cfg.shellNu=.37;
assert(cfg.coreBulkModulus==1.5e9);
r=linspace(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,101)';
shell=shm.mechanics.threeRegionCapsule(1e6*eye(3),[r,0*r,0*r],cfg,Core="liquid");
lame=shm.mechanics.thickSpherePressure(r(1),r(end),r,shell.corePressure,-shell.stress(1,1,end),cfg.shellE,cfg.shellNu);
radial=squeeze(shell.stress(1,1,:));
assert(max(abs(radial-lame.sigmaRR))/1e6<1e-9);
assert(shell.outer.tractionResidual<1e-9 && shell.inner.tractionResidual<1e-9);
writetable(table(r,radial,lame.sigmaHoop,lame.radialDisplacement, ...
    'VariableNames',{'radius_m','radial_Pa','hoop_Pa','displacement_m'}),fullfile(here,'MATLAB_SHELL_RADIAL.csv'));

E=cfg.matrixE; nu=cfg.matrixNu;
stress=2e6; a=1e-3; ep=E/(1-nu^2);
x=linspace(-a,a,101)';
opening=4*stress/ep*sqrt(max(0,a^2-x.^2));
K=stress*sqrt(pi*a); G=K^2/ep;
assert(opening(1)==0 && opening(end)==0 && G>0);
assert(max(abs(opening-flipud(opening)))<1e-12);
writetable(table(x,opening,'VariableNames',{'x_m','opening_m'}),fullfile(here,'MATLAB_HOMOGENEOUS_OPENING.csv'));

a03=fullfile(root,'MICROCAPSULE_REAL_ANSYS_SIMULATION','remaining_stages_validation', ...
    'v20261116_04','07_numerical_verification','three_grid_native_study','08_fluent_cases','CFD01_L1_A03');
flow=jsondecode(fileread(fullfile(a03,'execution.json')));
g=flow.geometry; h=g.aperture_m; w=g.equivalent_depth_m;
mu=.004; tension=.032; dp=2*tension*cos(flow.native_angle_with_units{1})/h;
neck=g.Ro_m-g.crack_paths_m(1,1);
R=12*mu*neck/(w*h^3);
time=[0;15e-9;16.5e-9;9e-6];
slit=finiteSlit(time,h,w,g.crack_paths_m(end,1)-g.Ro_m,mu,dp,R,flow.initial_liquid_m3);
assert(all(diff(slit.filled_m3)>=0) && abs(dp-3200)<1e-8);
assert(max(abs(slit.filled_m3+slit.remaining_m3-flow.initial_liquid_m3))<1e-25);
writetable(table(time,slit.front_m,slit.filled_m3,slit.remaining_m3,slit.flow_m3_s, ...
    'VariableNames',{'time_s','ideal_front_m','ideal_filled_m3','ideal_remaining_m3','ideal_flow_m3_s'}), ...
    fullfile(here,'MATLAB_A03_SLIT_BOUND.csv'));
out=struct('version',version,'assertions','PASS', ...
    'G01_uncracked_hydrostatic',struct('scope','Infinite uncracked matrix under 1 MPa tensile mean stress', ...
    'radius_m',r(end),'shell_m',r(end)-r(1),'core_bulk_Pa',cfg.coreBulkModulus, ...
    'pressure_increment_Pa',shell.corePressure,'outer_radial_displacement_m',lame.radialDisplacement(end), ...
    'inner_hoop_Pa',lame.sigmaHoop(1)), ...
    'homogeneous_center_crack',struct('scope','Plane strain, infinite matrix, two straight fronts, 2 MPa remote tension. Reference for extrusion only.', ...
    'half_crack_m',a,'stress_Pa',stress,'K_Pa_sqrt_m',K,'G_J_m2',G,'max_opening_m',max(opening)), ...
    'A03_rigid_slit',struct('scope','Ideal prewetted equivalent neck, constant capillary drive, finite liquid supply. Actual A03 starts with gas in the entrance.', ...
    'capillary_Pa',dp,'resistance_Pa_s_m3',R,'finite_stop_s',slit.stopTime_s));
f=fopen(fullfile(here,'MATLAB_MODE_I.json'),'w');
cleanup=onCleanup(@()fclose(f));
fwrite(f,jsonencode(out,PrettyPrint=true),'char');
disp(jsonencode(out));
end
