function matlab_v06_reference()
% Compare matched stationary G01 energies and a separate epoxy comparator.
here = fileparts(mfilename('fullpath'));
previous = fullfile(here,'..','WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04');
admission = jsondecode(fileread(fullfile(here,'MODE_I_NUMERICAL_ADMISSION.json')));
loadStudy = jsondecode(fileread(fullfile(here,'G01_V06_SCALING.json')));
prior = jsondecode(fileread(fullfile(here,'..','WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05','G01_L1_NATIVE_AREA.json')));
cavity = jsondecode(fileread(fullfile(previous,'MATLAB_V04_RESULTS.json')));

small = loadStudy.cases.less.states;
large = loadStudy.cases.more.states;
volume = cavity.G01_native_geometry_cavity_checks(1).initial_volume_m3;
coreK = 1.5e9;
area = loadStudy.one_face_delta_area_m2;
pSmall = [small.pressure_increment_Pa];
pLarge = [large.pressure_increment_Pa];
solidG = ([small.solid_energy_J]-[large.solid_energy_J])/area;
cavityG = volume*(pSmall.^2-pLarge.^2)/(2*coreK*area);
totalG = solidG+cavityG;
nativeG = [loadStudy.results.native_G_J_m2];
partitionMismatch = abs(totalG-nativeG)./abs(nativeG);
assert(max(partitionMismatch) < 1e-8);
assert(contains(admission.method_scope, 'stationary', 'IgnoreCase', true));
dNm = [loadStudy.results.support_separation_nm];
coarseG10 = loadStudy.V04_G_10nm_J_m2;
powerLaw = polyfit(log([dNm 10]),log([totalG coarseG10]),1);

% Brown, White & Sottos (2004), neat EPON 828 / 12 pph DETA.
% Unpaired modulus and toughness bounds are a sensitivity envelope only.
% Poisson's ratio below is the G01 elastic fixture, not a measured value for this comparator.
young = [3.3 3.4 3.5]*1e9;
toughness = [0.51 0.55 0.59]*1e6;
nu = 0.35;
[Egrid,Kgrid] = meshgrid(young,toughness);
referenceGc = Kgrid.^2*(1-nu^2)./Egrid;
finestG = prior.matches(1).native_stationary_window_G_J_m2;
ratio = finestG./referenceGc;
linearMultiplier = sqrt(referenceGc/finestG);
assert(all(referenceGc>0,'all') && all(ratio<1,'all'));

results = struct('matlab_version',version,'command','matlab_v06_reference()', ...
    'assertions','PASS','separation_nm',dNm,'solid_G_J_m2',solidG,'cavity_G_J_m2',cavityG, ...
    'G_J_m2',totalG,'relative_partition_mismatch',partitionMismatch, ...
    'L0_10nm_G_J_m2',coarseG10,'coarse_loglog_G_exponent',powerLaw(1), ...
    'baseline_L1_10nm_window_G_J_m2',finestG,'comparator_modulus_Pa',young, ...
    'comparator_toughness_Pa_sqrt_m',toughness,'poisson_ratio_conditional',nu, ...
    'conditional_plane_strain_Gc_J_m2',referenceGc, ...
    'window_G_over_conditional_Gc',ratio,'formal_linear_displacement_multiplier',linearMultiplier, ...
    'formal_relative_support_displacement_nm',10*linearMultiplier, ...
    'physical_target_initiation','BLOCKED BY TARGET MATERIAL AND LOCAL FRACTURE QUALIFICATION', ...
    'comparator_source','https://doi.org/10.1023/B%3AJMSC.0000016173.73733.dc');
path = fullfile(here,'MATLAB_V06_RESULTS.json');
assert(~isfile(path));
f = fopen(path,'w');
assert(f >= 0);
closeResult = onCleanup(@()fclose(f)); %#ok<NASGU>
fprintf(f,'%s\n',jsonencode(results,'PrettyPrint',true));
disp(results)
end
