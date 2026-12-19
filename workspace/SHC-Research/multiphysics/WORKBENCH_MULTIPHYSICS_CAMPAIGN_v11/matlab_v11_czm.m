function matlab_v11_czm()
% Verify a conditional Mode I matrix traction law under the V11 geometry scope.
here = fileparts(mfilename('fullpath'));
campaigns = fileparts(here);
prior = jsondecode(fileread(fullfile(campaigns, ...
    'WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10','G01_PMMA_SHELL_SENSITIVITY.json')));
w = prior.weighted_epoxy_fracture.windows;
window = w([w.radius_um] == 5.25);
assert(isscalar(window));
referenceOpening = prior.states(end).support_separation_m;
assert(abs(referenceOpening - 50e-9) < 1e-14);
E = 3.4e9;
nu = 0.35;
planeStrainModulus = E / (1 - nu^2);
ki = [0.51 0.55 0.59] * 1e6;
strength = [35 39 43] * 1e6;
gc = ki.^2 / planeStrainModulus;
% Conservative bounds also include reported bulk modulus uncertainty.
gcCorners = [ki(1)^2*(1-nu^2)/3.5e9, ki(3)^2*(1-nu^2)/3.3e9];
alpha = 2.5e-5;
deltaEnd = 2 * gc(2) / strength(2);
deltaPeak = alpha * deltaEnd;
Kn = strength(2) / deltaPeak;
% Include the exact bilinear breakpoints in the quadrature.
delta = [linspace(0, deltaPeak, 41), linspace(deltaPeak, deltaEnd, 122)];
delta(42) = [];
traction = min(Kn * delta, strength(2) * (deltaEnd - delta) / (deltaEnd - deltaPeak));
energy = trapz(delta, traction);
assert(abs(energy / gc(2) - 1) < 1e-12);
nominalCritical = referenceOpening * ki / window.interaction_KI_Pa_sqrt_m;
loads = referenceOpening * (1:4)/4;
screenKi = window.interaction_KI_Pa_sqrt_m * loads / referenceOpening;
screenG = screenKi.^2 / planeStrainModulus;
laws = struct('sigma_n_Pa',strength(2),'delta_end_m',deltaEnd,'alpha',alpha, ...
    'delta_peak_m',deltaPeak,'normal_stiffness_Pa_per_m',Kn, ...
    'fracture_energy_J_m2',gc(2),'analytical_traction_area_J_m2',energy, ...
    'C1_to_C5',[strength(2),deltaEnd,-strength(2),deltaEnd,alpha], ...
    'tangential_rule','Numerical placeholder under Mode I dominated BILI. Do not infer shear calibration.', ...
    'reference_thickness_m',1e-6, ...
    'compliance_fraction_at_reference_thickness',planeStrainModulus/(Kn*1e-6));
screen = struct('support_separation_m',loads,'weighted_KI_screen_Pa_sqrt_m',screenKi, ...
    'weighted_G_screen_J_m2',screenG,'critical_support_separation_screen_m',nominalCritical, ...
    'characteristic_length_EprimeGc_over_strength_squared_m',planeStrainModulus*gc(2)/strength(2)^2);
record = struct('version',version(),'target','Original G01 epoxy and PMMA capsule', ...
    'nominal_matrix_E_Pa',E,'nominal_matrix_nu',nu,'plane_strain_Eprime_Pa',planeStrainModulus, ...
    'tensile_strength_proxy_Pa',strength,'cohesive_law',laws, ...
    'comparator_KIc_Pa_sqrt_m',ki,'comparator_Gc_corner_bounds_J_m2',gcCorners, ...
    'screen',screen,'meniscus_fixture_pressure_jump_Pa',0.032*(2*cos(pi/3)/20e-6), ...
    'scope','Same-project conditional matrix comparator. Critical displacement is a screening estimate. Retain 50 nm upper load and the V10 pressure-volume model, no physical onset inference.', ...
    'material_doi','10.1023/B:JMSC.0000016173.73733.dc', ...
    'native_reference','../WORKBENCH_MULTIPHYSICS_CAMPAIGN_v10/G01_PMMA_SHELL_SENSITIVITY.json');
filename = fullfile(here,'MATLAB_V11_FRACTURE_SCREEN.json');
assert(~isfile(filename));
fid = fopen(filename,'wt');
assert(fid > 0);
cleanup = onCleanup(@() fclose(fid));
fprintf(fid,'%s\n',jsonencode(record,PrettyPrint=true));
curve = fullfile(here,'MATLAB_V11_BILINEAR_MODE_I.csv');
assert(~isfile(curve));
writetable(table(delta.',traction.','VariableNames',{'Opening_m','NormalTraction_Pa'}),curve);
disp(record);
end
