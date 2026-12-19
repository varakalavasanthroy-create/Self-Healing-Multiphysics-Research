function matlab_v10_pmma()
% Execute the existing Lamé shell implementation at this project's G01 dimensions.
root = fileparts(fileparts(pwd));
addpath(fullfile(root,'models','analytical-v1','engineering_enhancement','framework'));
source = which('shm.mechanics.thickSpherePressure');
assert(~isempty(source));
v09 = fullfile(fileparts(pwd),'WORKBENCH_MULTIPHYSICS_CAMPAIGN_v09');
prev = jsondecode(fileread(fullfile(v09,'MECHANICAL_V09_READBACK.json')));
native = prev.states(end);
% Pressure increments use the same reference on both sides.
a = 88.2e-6;
b = 90e-6;
radius = linspace(a,b,101).';
modulus = [3.12e9,2.386e9,3.495e9];
cases = [];
for E = modulus
    f = shm.mechanics.thickSpherePressure(a,b,radius,native.native_HDSP_Pa,0,E,.37);
    assert(abs(f.sigmaRR(1)+native.native_HDSP_Pa)<1e-6);
    assert(abs(f.sigmaRR(end))<1e-6);
    cases(end+1,:) = [E,f.sigmaRR(1),f.sigmaHoop(1),f.radialDisplacement(1), ...
        f.radialDisplacement(end),3*f.radialDisplacement(1)/a]; %#ok<AGROW>
end
assert(max(abs(cases(:,3)-cases(1,3)))<1e-6);
assert(abs(cases(2,4)/cases(1,4)-modulus(1)/modulus(2))<1e-12);
writetable(array2table(cases,'VariableNames',{'PMMA_E_Pa','inner_radial_stress_Pa', ...
    'inner_hoop_stress_Pa','inner_radial_displacement_m','outer_radial_displacement_m', ...
    'linearized_relative_cavity_volume_change'}),'MATLAB_PMMA_SPHERE_SENSITIVITY.csv');
% Talebi et al. same-study bulk PMMA properties. Hulls and interfaces require other tests.
bulk_E = 2.45e9;
bulk_nu = .400;
bulk_KIc = 1.62e6;
bulk_UTS = 53.5e6;
bulk_GIc = (1-bulk_nu^2)*bulk_KIc^2/bulk_E;
interface_G1c = 47.3;
v = struct('matlab_version',version,'shell_family','PMMA', ...
    'actual_shell_tensile_stress_V09_Pa',prev.native_element_averaged_shell_max_principal_stress_Pa, ...
    'shell_pressure_only_inner_hoop_Pa',cases(1,3), ...
    'pressure_only_compliance_increase_lower_modulus',cases(2,4)/cases(1,4)-1, ...
    'bulk_PMMA_compared_UTS_Pa',bulk_UTS,'bulk_PMMA_compared_KIc_Pa_sqrt_m',bulk_KIc, ...
    'bulk_PMMA_compared_GIc_J_m2',bulk_GIc,'interface_test_comparator_G1c_J_m2',interface_G1c, ...
    'terminal_V09_shell_peak_fraction_of_coupon_UTS', ...
    prev.native_element_averaged_shell_max_principal_stress_Pa/bulk_UTS, ...
    'liquid_modulus_retained_Pa',1.5e9,'liquid_density_retained_kg_m3',970, ...
    'liquid_equivalent_sound_speed_m_s',sqrt(1.5e9/970), ...
    'bulk_property_source','https://www.mdpi.com/2073-4360/15/11/2454', ...
    'scope','Unconfined pressure-only sphere equation and laboratory coupon comparators. Neither establishes the actual shell tensile failure, interface traction law, or liquid modulus.');
fp=fopen('MATLAB_V10_PMMA_RESULTS.json','w');
assert(fp>=0); fprintf(fp,'%s\n',jsonencode(v,'PrettyPrint',true)); fclose(fp);
disp(jsonencode(v));
end
