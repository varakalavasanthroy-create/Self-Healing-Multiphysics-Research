function results = test_crackPlaneStressField()
%TEST_CRACKPLANESTRESSFIELD Regression + K-dominance audit for the Stage 4 correction.
%   Requires the original MATLAB project on the path (added via addpath below,
%   NOT copied or modified) so the regression check can compare against the
%   real, unmodified original functions.
    projectRoot = "C:\Users\vasan\OneDrive\Desktop\self healinh\matlab\SelfHealingMicrocapsule_PHASE0_PHASE10_v2";
    implRoot = fileparts(mfilename('fullpath'));
    implRoot = fullfile(fileparts(implRoot), "implementation");
    addpath(genpath(projectRoot));
    addpath(implRoot);

    results = struct();
    cfg = ProjectConfig();

    % --- Test 1: regression -- new function must reproduce the ORIGINAL inline formula ---
    distance = cfg.capsuleDistanceOverD*cfg.capsuleDiameter;
    oldStress = cfg.stressIntensity/sqrt(2*pi*distance);
    field = crackPlaneStressField(cfg.stressIntensity, distance);
    newStress = field.p;
    relError = abs(newStress - oldStress)/oldStress;
    results.test1_regression_relError = relError;
    results.test1_PASS = relError < 1e-12;

    % --- Test 2: K-dominance check using the PROJECT'S ACTUAL configured d=5D value ---
    fieldReal = crackPlaneStressField(cfg.stressIntensity, distance, ...
        CapsuleOuterRadius=cfg.capsuleOuterRadius, ...
        CharacteristicCrackLength=cfg.crackMouthPosition);
    results.test2_configuredDistance_m = distance;
    results.test2_nearFieldRatio = fieldReal.nearFieldRatio;   % distance / capsuleOuterRadius
    results.test2_farFieldRatio = fieldReal.farFieldRatio;     % distance / crackMouthPosition
    results.test2_kDominant = fieldReal.kDominant;
    results.test2_PASS = fieldReal.kDominant;

    % --- Test 3: vectorized (per-capsule) distance capability, synthetic illustrative check ---
    % NOT evidence-based -- purely confirms the function handles a vector input
    % correctly, since no literature-backed per-capsule distance distribution exists.
    syntheticDistances = distance*[0.5, 1, 2, 4];
    fieldVec = crackPlaneStressField(cfg.stressIntensity, syntheticDistances, ...
        CapsuleOuterRadius=cfg.capsuleOuterRadius);
    expectedMonotonic = all(diff(fieldVec.p) < 0);  % stress must DECREASE with distance
    results.test3_monotonicDecrease_PASS = expectedMonotonic;
    results.test3_values = fieldVec.p;

    results.allPASS = results.test1_PASS && results.test2_PASS && results.test3_monotonicDecrease_PASS;
end
