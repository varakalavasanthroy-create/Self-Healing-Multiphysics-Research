function matlab_v05_reference()
% Independent energy accounting and finite-load-path and capillary references.
here = string(fileparts(mfilename('fullpath')));
v04 = fullfile(here, '..', 'WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04');
area = readStruct(fullfile(v04, 'G01_NATIVE_AREA_CROSSCHECK.json'));
path = readtable(fullfile(v04, 'MECH_NATIVE_LOAD_PATH_SOLID_NODES.csv'));
staticDir = fullfile(v04, 'A03_STATIC_INTERFACE_02');
plan = readStruct(fullfile(staticDir, 'PLAN.json'));
staticResult = readStruct(fullfile(staticDir, 'EXECUTION.json'));

assert(string(area.cases(1).label) == "less" && string(area.cases(2).label) == "more");
caseArea = reshape([area.cases.one_face_crack_area_m2], [], 1);
solid = reshape([area.cases.native_solid_energy_J], [], 1);
core = reshape([area.cases.core_elastic_energy_J], [], 1);
saved = reshape([area.cases.total_energy_J], [], 1);
work = reshape([area.cases.reaction_half_work_J], [], 1);
deltaA = diff(caseArea);
assert(deltaA > 0 && abs(deltaA/area.delta_crack_area_m2-1) < 1e-9);
assert(max(abs((solid+core)./saved-1)) < 1e-13);
gSolid = -diff(solid)/deltaA;
gCore = -diff(core)/deltaA;
gTotal = -diff(saved)/deltaA;
gWork = -diff(work)/deltaA;
assert(abs((gSolid+gCore)/gTotal-1) < 1e-11);
assert(abs(gTotal/area.re_equilibrated_native_G_J_m2-1) < 1e-9);
energySigns = struct('scope', 'One L0 finite-area pair, fixed prescribed displacement and identical energy model', ...
    'delta_crack_area_m2', deltaA, 'solid_G_J_m2', gSolid, 'core_G_J_m2', gCore, ...
    'total_G_J_m2', gTotal, 'reaction_half_work_G_J_m2', gWork, ...
    'core_fraction_of_solid_release', gCore/gSolid, ...
    'half_work_relative_difference', abs(gWork/gTotal-1), ...
    'per_state_work_minus_stored_J', work-saved, ...
    'uncorrelated_response_mismatch_indicator_J_m2', sum(abs(work-saved))/deltaA, ...
    'response_mismatch_indicator_relative_to_G', sum(abs(work-saved))/abs(diff(saved)));

s = path.solver_time;
assert(isequal(s, [0.25; 0.50; 0.75; 1]));
force = path.top_axial_reaction_N;
pressure = path.core_pressure_increment_Pa;
total = path.solid_energy_J + path.cavity_small_strain_energy_J;
lambdaSquared = s.^2;
reactionScaling = force./(force(end)*s)-1;
pressureScaling = pressure./(pressure(end)*s)-1;
energyScaling = total./(total(end)*lambdaSquared)-1;
% Both prescribed-displacement faces have the same relative loading history.
topDisplacement = path.maximum_displacement_m;
assert(max(abs(topDisplacement/(topDisplacement(end))./s-1)) < 1e-12);
relativeRamp = max(abs(path.net_axial_reaction_N)./force);
workRecord = path.external_prescribed_displacement_work_J;
halfWorkByReaction = (force-path.bottom_axial_reaction_N).*topDisplacement/2;
segmentedWork = cumtrapz([0;topDisplacement], [0;force-path.bottom_axial_reaction_N]);
assert(max(abs(segmentedWork(2:end)./workRecord-1)) < 1e-10);
segmentRelative = segmentedWork(2:end)./total-1;
loadPath = struct('scope', 'Four L0 terminal fractions under prescribed displacement with linearized elastic expectations', ...
    'load_fraction', s, 'reaction_scaling_relative', reactionScaling, ...
    'core_pressure_scaling_relative', pressureScaling, 'stored_energy_scaling_relative', energyScaling, ...
    'max_absolute_reaction_scaling_relative', max(abs(reactionScaling)), ...
    'max_absolute_core_pressure_scaling_relative', max(abs(pressureScaling)), ...
    'max_absolute_stored_energy_scaling_relative', max(abs(energyScaling)), ...
    'maximum_net_to_top_reaction_ratio', relativeRamp, ...
    'half_work_relative_to_segmented', halfWorkByReaction./segmentedWork(2:end)-1, ...
    'segmented_reaction_work_J', segmentedWork(2:end), 'segmented_work_minus_energy_relative', segmentRelative, ...
    'native_total_energy_J', total);

% Surface tension inferred from frozen V04 parameters and checked against the deck value.
radius = plan.radius_m;
sigma = plan.pressure_jump_ref_Pa*radius;
assert(abs(sigma-.032) < 1e-14 && radius == 30e-6);
radiusFromArea = staticResult.initial.liquid_equivalent_radius_m;
radiusFromJump = sigma/staticResult.terminal.pressure_jump_Pa;
capillary = struct('scope', 'Independent planar V04 circular diagnostic. A03 has a different interface geometry.', ...
    'surface_tension_N_m', sigma, 'reference_circle_radius_m', radius, 'circle_area_m2', pi*radius^2, ...
    'continuum_jump_Pa', sigma/radius, 'initial_radius_from_native_liquid_area_m', radiusFromArea, ...
    'initial_liquid_area_relative_difference', (radiusFromArea/radius)^2-1, ...
    'jump_from_liquid_area_equivalent_radius_Pa', sigma/radiusFromArea, ...
    'native_terminal_jump_Pa', staticResult.terminal.pressure_jump_Pa, ...
    'native_terminal_jump_difference_relative', staticResult.terminal.pressure_jump_Pa/(sigma/radius)-1, ...
    'circle_radius_inferred_from_native_terminal_jump_m', radiusFromJump, ...
    'inferred_radius_relative_difference', radiusFromJump/radius-1, ...
    'slit_widths_m', [10e-6;20e-6], 'reference_angle_degrees', 60, ...
    'ideal_slit_jump_Pa', 2*sigma*cosd(60)./[10e-6;20e-6]);
assert(abs(capillary.native_terminal_jump_difference_relative-staticResult.terminal.relative_pressure_difference) < 1e-13);

out = struct('matlab_version', version, 'numerical_assertions', 'PASS', ...
    'G01_energy_partition', energySigns, 'G01_load_path', loadPath, 'planar_static_capillary_check', capillary);
target = fullfile(here, 'MATLAB_V05_RESULTS.json');
assert(~isfile(target), 'Refusing to overwrite a MATLAB result');
file = fopen(target, 'wt', 'n', 'UTF-8');
assert(file > 0);
cleanup = onCleanup(@() fclose(file)); %#ok<NASGU>
fprintf(file, '%s\n', jsonencode(out, 'PrettyPrint', true));
disp(out);
end

function data = readStruct(file)
data = jsondecode(fileread(file));
end
