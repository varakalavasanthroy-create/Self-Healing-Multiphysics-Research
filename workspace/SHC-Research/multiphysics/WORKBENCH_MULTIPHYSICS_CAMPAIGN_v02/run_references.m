function run_references()
% Deterministic numerical references. Every new output stays in this version.
here=fileparts(mfilename('fullpath'));
root=fileparts(fileparts(here));
framework=fullfile(root,"models","analytical-v1","engineering_enhancement","framework");
addpath(framework);
setupFramework();
addpath(fullfile(root,"multiphysics","v20261115_01","IMPROVED_MATLAB_FRAMEWORK"));
out=struct;
out.matlabVersion=version;
out.sphereScope="Uncracked bonded infinite matrix under specified uniform +1 MPa tensile mean stress. Geometry and elastic inputs match their named variants. Not the G01 cracked load.";
radii=[47 50;88.2 90;88.2 90]*1e-6;
K=[1.5 1.5 2]*1e9;
names=["Analytical_47_50","G01_geometry_K1p5","G01_geometry_K2p0"];
tbl=[];
for i=1:3
    cfg=ProjectConfig();
    cfg.capsuleDiameter=2*radii(i,2);
    cfg.shellThickness=diff(radii(i,:));
    cfg.coreBulkModulus=K(i);
    r=linspace(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,81)';
    sol=shm.mechanics.threeRegionCapsule(1e6*eye(3),[r,0*r,0*r],cfg,Core="liquid");
    shell=shm.mechanics.thickSpherePressure(cfg.capsuleInnerRadius,cfg.capsuleOuterRadius,r, ...
        sol.corePressure,-sol.stress(1,1,end),cfg.shellE,cfg.shellNu);
    err=max(abs(shell.sigmaRR-squeeze(sol.stress(1,1,:))))/1e6;
    assert(err<1e-9 && sol.outer.tractionResidual<1e-9 && sol.inner.tractionResidual<1e-9);
    out.capsule(i)=struct('name',names(i),'inner_m',r(1),'outer_m',r(end),'K_Pa',K(i), ...
        'corePressureIncrement_Pa',sol.corePressure,'outerDisplacement_m',shell.radialDisplacement(end), ...
        'innerHoopStress_Pa',shell.sigmaHoop(1),'lameRadialResidualRelative',err, ...
        'outerTractionResidualRelative',sol.outer.tractionResidual);
    tab=table(repmat(names(i),numel(r),1),r,shell.sigmaRR,shell.sigmaHoop,shell.radialDisplacement, ...
        'VariableNames',{'variant','radius_m','radial_stress_Pa','hoop_stress_Pa','displacement_m'});
    if isempty(tbl), tbl=tab; else, tbl=[tbl;tab]; end
end
writetable(tbl,fullfile(here,"MATLAB_CAPSULE_FIELDS.csv"));
E=3.4e9; nu=.35; R=1e-3; delta=4e-7;
Es=E/(1-nu^2); a=sqrt(R*delta); F=4*Es*a^3/(3*R);
out.hertz=struct('axisym_radius_m',a,'force_N',F,'peak_Pa',3*F/(2*pi*a^2), ...
    'indentation_m',delta,'elastic_work_J',2*F*delta/5);
prism=readtable(fullfile(here,"PRISM_POSITIVE_OPEN_REFERENCE.csv"));
g=500*max(-prism.x_mm,0).^2;
assert(max(abs(g-prism.reference_gap_nm))<1e-10);
out.prism=struct('reference_min_positive_nm',min(g(g>0)),'reference_max_nm',max(g), ...
    'separable_points',sum(g>0),'shared_points',sum(g==0),'initial_clearance_nm',0);
slit=fullfile(root,"research","architecture_f","v20261108_01","runs", ...
    "7f5252d1-d0d7-442f-b6b4-9277ac3211c8");
p=jsondecode(fileread(fullfile(slit,"transport_matlab","reference.json")));
n=jsondecode(fileread(fullfile(slit,"fluent_v2_32_continued","execution.json")));
q=p.h_m^3*p.delta_p_Pa/(12*p.mu_Pa_s*p.L_m);
m=p.rho_kg_m3*q;
out.matchedSinglePhaseSlit=struct('analyticalMassFlow_kg_s_per_m',m, ...
    'nativeMassFlow_kg_s_per_m',mean(abs([n.mass_rates.inlet,n.mass_rates.outlet])), ...
    'relativeFlowDifference',abs(mean(abs([n.mass_rates.inlet,n.mass_rates.outlet]))-m)/m);
d=fullfile(root,"MICROCAPSULE_REAL_ANSYS_SIMULATION","08_fluent_cases","CFD01_L1_A02");
a02=jsondecode(fileread(fullfile(d,"execution.json"))); geo=a02.geometry;
history=jsondecode(fileread(fullfile(d,"history.json")));
time=[history.physical_time_s]';
h=geo.aperture_m; w=geo.equivalent_depth_m;
mu=.004; sigma=.032; theta=pi/3; dp=2*sigma*cos(theta)/h;
L=geo.crack_paths_m(end,1)-geo.Ro_m;
neck=geo.Ro_m-geo.crack_paths_m(1,1);
Rn=12*mu*neck/(w*h^3);
ideal=finiteSlit(time,h,w,L,mu,dp,Rn,history(1).total_liquid_m3);
writetable(table(time,ideal.front_m,ideal.filled_m3,ideal.flow_m3_s,[history.crack_liquid_m3]', ...
    [history.equivalent_crack_liquid_length_m]', 'VariableNames',{'time_s','ideal_front_m', ...
    'ideal_filled_m3','ideal_flow_m3_s','native_crack_liquid_m3','native_equivalent_length_m'}), ...
    fullfile(here,"MATLAB_FLUENT_A02_MODEL_FORM_TABLE.csv"));
out.prescribedOpeningA02=struct('t_s',time(end),'analyticalCapillaryPressure_Pa',dp, ...
    'assumedSlitNeck_R_Pa_s_m3',Rn,'analyticFront_m',ideal.front_m(end), ...
    'actualCFDEquivalentLiquidLength_m',history(end).equivalent_crack_liquid_length_m, ...
    'scope',"Ideal liquid-filled slit neck, uniform wetting and constant drive. A02 starts with a gas-filled curved entry and has dynamic VOF interfaces. This branch gives conditional model-form comparison only.");
file=fopen(fullfile(here,"MATLAB_REFERENCE_RESULTS.json"),"w");
cleanup=onCleanup(@() fclose(file));
fwrite(file,jsonencode(out,PrettyPrint=true),"char");
disp(jsonencode(out));
end
