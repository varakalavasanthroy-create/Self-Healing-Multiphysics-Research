function results = runPhase4(cfg)
%RUNPHASE4 Exact three-region elasticity.
%   RESULTS = RUNPHASE4(CFG) derives and verifies the Navier modes, solves the
%   exact three-region problem for both the crack-tip and remote load cases,
%   verifies every limiting case, and checks the mandatory Phase 4 regression
%   benchmarks.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P4  exact three-region elasticity");
    results.phase = "P4";
    results.configId = cfg.configId;

    results.navier = verifyNavierResidual();
    logMessage("PASS", sprintf("Navier residual identically zero for all four n = 2 modes (numeric max %.2e)", ...
        results.navier.maxNumericResidual));

    results.crackTip = crackTipShellStress(cfg, Loading="crack tip");
    results.remote = crackTipShellStress(cfg, Loading="remote");
    state = crackTipStressState(cfg);
    results.cavity = solveGoodierCavity(state.deviatoricAmplitude, state.sigmaM, cfg);
    results.limits = verifyThreeRegionLimits(cfg);

    benchmarks = regressionBenchmarks();
    observedTip = results.crackTip.maxPrincipal/1e6;
    observedRemote = results.remote.maxPrincipal/1e6;
    observedC2Tip = results.crackTip.C2/1e6;
    observedC2Remote = results.remote.C2/1e6;
    quantity = ["sigma1max crack tip"; "sigma1max remote"; "C2 crack tip"; "C2 remote"];
    observed = [observedTip; observedRemote; observedC2Tip; observedC2Remote];
    expected = [benchmarks.sigma1CrackTipMPa; benchmarks.sigma1RemoteMPa; ...
        benchmarks.c2CrackTipMPa; benchmarks.c2RemoteMPa];
    unit = repmat("MPa", 4, 1);
    relativeError = abs(observed - expected)./abs(expected);
    passed = relativeError < benchmarks.relativeTolerance;
    results.regression = table(quantity, observed, expected, unit, relativeError, passed);
    guardRequire(all(passed), ...
        "runPhase4: a mandatory regression benchmark changed - STOP and investigate, do not overwrite the benchmark");

    quantityName = ["peak shell principal stress"; "peak radius r/b"; "peak angle"; ...
        "C0"; "C2"; "core pressure"; "Goodier peak hoop stress"; ...
        "Goodier stress concentration"; "max interface residual"; ...
        "deviatoric condition number"];
    value = [results.crackTip.maxPrincipal; results.crackTip.peakRadiusOverOuter; ...
        results.crackTip.peakThetaDeg; results.crackTip.C0; results.crackTip.C2; ...
        results.crackTip.corePressure; results.cavity.peakHoopStress; ...
        results.cavity.stressConcentrationFactor; results.crackTip.maxResidual; ...
        results.crackTip.deviatoric.conditionNumber];
    unitName = ["Pa"; "-"; "deg"; "Pa"; "Pa"; "Pa"; "Pa"; "-"; "-"; "-"];
    results.summary = table(quantityName, value, unitName, ...
        VariableNames=["quantity", "value", "unit"]);

    guardRequire(results.limits.allPass, "runPhase4: a limiting-case verification failed");
    results.status = "GREEN";
    results.statusNote = sprintf("Exact three-region solution verified. The four " + ...
        "n = 2 modes satisfy the Navier equations identically. All five limiting " + ...
        "cases pass, interface continuity holds to %.2e relative and the Legendre " + ...
        "reconstruction to %.2e. Peak shell principal stress %.4f MPa at r/b = %.4f " + ...
        "and theta = %.1f degrees, i.e. on the inner shell surface. No chi " + ...
        "interpolation, no G_eff and no Lame-on-a-legacy-number anywhere in this path.", ...
        results.limits.continuityResidual, results.limits.legendreResidual, ...
        observedTip, results.crackTip.peakRadiusOverOuter, results.crackTip.peakThetaDeg);

    savePhaseResults("phase4", results);
    sections = struct("heading", {"Status", "Mandatory regression benchmarks", ...
        "Limiting-case verification", "Solution summary"}, ...
        "body", {results.status + " - " + results.statusNote, results.regression, ...
        results.limits.summary, results.summary});
    writeReport("PHASE4_REPORT.md", "Phase 4 - Exact Three-Region Elasticity", sections);
    logMessage("PASS", "P4 complete: " + results.status);
end
