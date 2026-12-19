% Independent MATLAB checks of saved Stage 6C6 metrics. These are not a Workbench solve.
d = fileparts(mfilename('fullpath'));
base = fullfile(d, '..', 'v20261118_06C6');
h = readtable(fullfile(base,'HERTZ_MESH_RESULTS.csv'));
E = 3400; nu = 0.35; R = 1; delta = 0.0004; Eprime = E/(1-nu^2);
a = sqrt(R*delta); F = 4*Eprime*a^3/(3*R); p0 = 3*F/(2*pi*a^2);
forceMismatch = abs(h.F_pilot_N - h.F_support_N)./F;
meshForce = abs(h.F_pilot_N(end)/h.F_pilot_N(end-1)-1);
assert(forceMismatch(end) < 0.001 && meshForce < 0.05)
old = jsondecode(fileread(fullfile(base,'ORIGINAL_HERTZ_INDEPENDENT_FORCE_AUDIT.json')));
oldMismatch = abs(old.bottom_reaction_N + old.pilot_reaction_N)/F;
prism = readtable(fullfile(base,'PRISM_OPENING_CONVERGENCE.csv'));
assert(prism.opening_L2_fraction(1) > 0.2 && all(prism.opening_L2_fraction(2:3) < 0.1))
assert(all(prism.terminal_positive_reference_gap_force_N == 0) && prism.terminal_force_N(3) > 1e-5)
ud = jsondecode(fileread(fullfile(base,'CONTACT_COMPATIBLE_FRACTURE.json')));
names = {'OPEN_TENSION','CLOSED_PRESSURE_CONTROL','CLOSED_SHEAR'};
g = zeros(1,3);
for j=1:3
    s = ud.benchmarks.(names{j}).states;
    potential = [s.elastic_energy_N_mm]-[s.outer_force_dot_displacement_N_mm];
    length = [s.half_crack_mm];
    g(j) = -1000*(potential(end)-potential(1))/(2*(length(end)-length(1)));
    assert(abs(g(j)-ud.benchmarks.(names{j}).central_J_m2)<1e-10)
end
out = struct('scope','Independent MATLAB recalculation of previously executed Stage 6C6 native evidence', ...
    'MATLAB',version,'Hertz_a_mm',a,'Hertz_force_N',F,'Hertz_peak_pressure_MPa',p0, ...
    'historical_force_imbalance_fraction',oldMismatch,'corrected_final_force_imbalance_fractions',forceMismatch, ...
    'between_finest_force_difference_fraction',meshForce,'prism_opening_L2_fractions',prism.opening_L2_fraction, ...
    'prism_remaining_force_N',prism.terminal_force_N,'fracture_G_J_m2',g,'fracture_reference_J_m2',1000*pi*4/Eprime);
target=fullfile(d,'MATLAB_STAGE6_REFERENCE_CHECK.json');
assert(~isfile(target),'A fresh verification receipt is required.')
fid=fopen(target,'w');
fprintf(fid,'%s\n',jsonencode(out,PrettyPrint=true));
fclose(fid);
disp(out);
