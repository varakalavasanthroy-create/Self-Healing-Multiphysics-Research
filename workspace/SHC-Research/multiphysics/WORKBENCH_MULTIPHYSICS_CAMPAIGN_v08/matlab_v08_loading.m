function matlab_v08_loading()
% Compare conditional fracture, bulk-stress and liquid-pressure screening limits.
here = fileparts(mfilename('fullpath'));
previous = fullfile(here,'..','WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07');
inputs = jsondecode(fileread(fullfile(previous,'MATLAB_V07_INPUTS.json')));
native = jsondecode(fileread(fullfile(previous,'G01_V07_NATIVE_LOAD_STUDY.json')));
reference = inputs.coarse_nominal_unperturbed_G01_reference;

u = [native.results.support_separation_nm]'*1e-9;
g = [native.results.G_J_m2]';
pressure = [native.results.most_negative_core_increment_kPa]'*1e3;
matStress = [native.results.maximum_matrix_principal_MPa]'*1e6;
shellStress = [native.results.maximum_shell_principal_MPa]'*1e6;
assert(all(u>0) && all(g>0) && all(pressure<0));
cG = (u.^2)\g;
cP = u\pressure;
cMatrix = u\matStress;
cShell = u\shellStress;
mismatch = abs(g-cG*u.^2)./g;
assert(max(mismatch)<1e-3);
poisson = inputs.poisson_ratio_fixture;
[moduli, toughness] = meshgrid(inputs.epoxy_literature_modulus_Pa, ...
                              inputs.epoxy_literature_Kic_Pa_sqrt_m);
gc = (1-poisson^2)*toughness.^2./moduli;
fractureScreen = reference.separation_m*sqrt(gc./inputs.admitted_fine_window_G_J_m2);
bulkStressScreen = inputs.epoxy_literature_tensile_strength_Pa./cMatrix;

% Pressures here are example inputs for sensitivity, not measured initial states.
initialAbsolute = [50e3,101325,200e3,500e3,1e6];
zeroPressureScreen = initialAbsolute/abs(cP);
pressureAtFractureScreen = abs(cP)*fractureScreen;
shellStressAtFractureScreen = cShell*fractureScreen;
scan = [10,15,20,25,30]*1e-9;
report = struct('matlab_version',version,'native_input_range_m',u,'native_G_J_m2',g, ...
    'G_fit_relative_mismatch',mismatch,'G_quadratic_coefficient',cG, ...
    'matrix_slope_Pa_per_m',cMatrix,'shell_slope_Pa_per_m',cShell,'cavity_slope_Pa_per_m',cP, ...
    'numerical_screen_displacement_m',scan,'coarse_window_G_screen_J_m2',cG*scan.^2, ...
    'matrix_element_average_peak_screen_Pa',cMatrix*scan, ...
    'shell_element_average_peak_screen_Pa',cShell*scan,'cavity_increment_screen_Pa',cP*scan, ...
    'epoxy_conditional_Gc_J_m2',gc,'bulk_tensile_comparator_Pa',inputs.epoxy_literature_tensile_strength_Pa, ...
    'formal_fracture_equality_displacement_m',fractureScreen, ...
    'formal_bulk_comparator_crossing_m',bulkStressScreen, ...
    'illustrative_initial_absolute_pressures_Pa',initialAbsolute, ...
    'formal_zero_absolute_displacement_m',zeroPressureScreen, ...
    'positive_initial_pressure_needed_to_avoid_formal_zero_at_fracture_equality_Pa',pressureAtFractureScreen, ...
    'formal_shell_stress_at_fracture_equality_Pa',shellStressAtFractureScreen, ...
    'qualification_scope', ['The checked low-load fixed-crack states are numerical. The extrapolated ', ...
    'order-of-events screen needs target pressure, phase stability, constitutive and local fracture calibration.']);
out = fullfile(here,'MATLAB_V08_LOADING_RESULTS.json');
assert(~isfile(out));
f = fopen(out,'w');
assert(f>=0);
cleanup=onCleanup(@()fclose(f)); %#ok<NASGU>
fprintf(f,'%s\n',jsonencode(report,'PrettyPrint',true));
disp(report)
end
