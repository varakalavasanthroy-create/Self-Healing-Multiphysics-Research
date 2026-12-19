function matlab_fluent_v06_reference()
% Independent boundary-flux and native-inventory check on the two solved trials.
here = fileparts(mfilename('fullpath'));
inputs = load(fullfile(here,'FLUENT_NATIVE_PHASE_INVENTORIES.mat'));
results = struct([]);
for i = 1:2
    trial = inputs.(sprintf('Trial%d',i));
    folder = fullfile(here,trial.folder);
    step = trial.time1-trial.time0;
    assert(abs(step-1.5e-9)<1e-15);
    area = trial.area_m2;
    fractions = [trial.alpha1-trial.alpha0; (1-trial.alpha1)-(1-trial.alpha0)];
    delta = sum(fractions .* area,2) .* flip(trial.densities_kg_m3(:));
    boundary = ["gas_vent"; "crack_exit"; "solid_wall"];
    flux = zeros(2,3);
    for j = 1:length(boundary)
        data = readtable(fullfile(folder,boundary(j)+"_NATIVE_FACE_FLUX.csv"));
        flux(:,j) = 0.5*step * [sum(data.liquid_start_kg_s_m + data.liquid_end_kg_s_m);
                                sum(data.gas_start_kg_s_m + data.gas_end_kg_s_m)];
    end
    combined = delta + sum(flux,2);
    ref = jsondecode(fileread(fullfile(folder,'PHASE_FLUX_EVIDENCE.json')));
    expected = [ref.phase_balances.phases.liquid.quadrature.trapezoid.global_net_kg_m;
                ref.phase_balances.phases.gas.quadrature.trapezoid.global_net_kg_m];
    mismatch = abs(combined-expected);
    assert(all(mismatch<1e-21));
    results(i).trial = trial.folder;
    results(i).time0_s = trial.time0;
    results(i).time1_s = trial.time1;
    results(i).liquid_then_gas_inventory_change_kg_m = delta;
    results(i).signed_outward_liquid_then_gas_flux_kg_m = flux;
    results(i).boundary_order = boundary;
    results(i).liquid_then_gas_closure_kg_m = combined;
    results(i).independent_closure_mismatch_kg_m = mismatch;
end
doc = struct('matlab_version',version,'checks','PASS','trials',results, ...
    'scope','MATLAB quadrature of native endpoint face samples and cell inventories for rejected A03 states.');
path = fullfile(here,'MATLAB_FLUENT_V06_RESULTS.json');
assert(~isfile(path));
f = fopen(path,'w');
assert(f >= 0);
guard = onCleanup(@()fclose(f)); %#ok<NASGU>
fprintf(f,'%s\n',jsonencode(doc,'PrettyPrint',true));
disp(doc)
end
