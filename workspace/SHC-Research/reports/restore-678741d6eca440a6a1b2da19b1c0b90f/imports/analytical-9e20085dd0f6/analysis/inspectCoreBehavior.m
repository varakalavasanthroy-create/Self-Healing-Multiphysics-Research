function results = inspectCoreBehavior()
    priorPath = path;
    restorePath = onCleanup(@() path(priorPath));
    root = fileparts(fileparts(mfilename('fullpath')));
    addpath(fullfile(root,'04_matlab_core','implementation'));
    f = crackPlaneStressField(1e6,1e-4);
    results.default_validity = f.kDominant;
    results.default_note = f.kDominanceNote;
    f = crackPlaneStressField(1e6,1e-4,CharacteristicCrackLength=1e-5);
    results.far_failure_validity = f.kDominant;
    results.far_failure_note = f.kDominanceNote;
    f = crackPlaneStressField(1e6,1e-4,CapsuleOuterRadius=0,CharacteristicCrackLength=-1);
    results.nonphysical_options_accepted = true;
    results.nonphysical_options_validity = f.kDominant;
    f = crackPlaneStressField(1e6,[1e-4,4e-4]);
    results.square_root_scaling_ratio = f.p(1)/f.p(2);
    f = crackPlaneStressField(1e6,[1e-4,4e-4],CapsuleOuterRadius=1e-5,CharacteristicCrackLength=0.01);
    results.valid_window = f.kDominant;
end
