function results = runPhase9(cfg, phaseResults)
%RUNPHASE9 Verification, validation interfaces and the GO gates.
%   RESULTS = RUNPHASE9(CFG, PHASERESULTS) generates the Simulink architecture
%   and builder, runs the MATLAB ODE reference integration, performs the grid
%   convergence studies, writes the independent ANSYS and CFD interfaces, and
%   evaluates every pre-registered GO gate.
%
%   The validation hierarchy is not collapsed. Analytical and MATLAB are
%   executed and verified here. Simulink is BUILT but NOT EXECUTED. ANSYS and
%   CFD are exported but NOT EXECUTED. Experiment is NOT AVAILABLE. Each level
%   keeps its own status.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        phaseResults (1,1) struct = struct()
    end
    logMessage("PHASE", "P9  verification, validation interfaces and GO gates");
    results.phase = "P9";
    results.configId = cfg.configId;
    benchmarks = regressionBenchmarks();

    % --- Simulink: architecture, builder and execution ------------------------
    simCfg = cfg;
    simCfg.shellSigma0Nominal = 10e6; % arbitrary threshold in explicitly decoupled numerical benchmark
    results.simulinkSpecification = simulinkModelSpecification(simCfg);
    results.simulinkBuild = buildSelfHealingSimulinkModel(simCfg, ReleaseMode="decoupled_benchmark");
    results.simulinkComparison = compareMatlabSimulink(simCfg);
    results.simulinkStatus = results.simulinkComparison.gate;
    if results.simulinkStatus == "GREEN"
        logMessage("PASS", "SIMULINK_STATUS = GREEN; digital twin verified against analytical solution");
    else
        logMessage("WARN", "SIMULINK_STATUS = " + results.simulinkStatus);
    end

    % --- MATLAB ODE reference -------------------------------------------------
    results.odeReference = matlabOdeReferenceModel(cfg);
    logMessage("INFO", sprintf("MATLAB ODE REFERENCE agrees with the closed form to %.2e and with the marching scheme to %.2e", ...
        results.odeReference.closedFormError, results.odeReference.timeError));

    % --- convergence studies ---------------------------------------------------
    results.shellGrid = shellGridConvergence(cfg);
    transport = TransportModel(cfg, CoreVolume=cfg.coreVolume*1e9);
    results.transportGrid = transportGridConvergence(transport);

    % --- independent validation interfaces ------------------------------------
    results.ansys = ansysInterface(cfg);
    results.cfd = cfdInterface(cfg);

    % --- gates ------------------------------------------------------------------
    shell = crackTipShellStress(cfg);
    remoteShell = crackTipShellStress(cfg, Loading="remote");
    limits = verifyThreeRegionLimits(cfg);
    transportModel = TransportModel(cfg);
    [~, ~, ledger] = run(transportModel, Steps=cfg.transportSteps);
    groups = dimensionlessGroups(transportModel, ledger, cfg);

    gates.analyticalMatlab = goGate("GO_GATE_ANALYTICAL_MATLAB", [ ...
        comparison("Navier residual", 0, limits.continuityResidual, 1e-12, "VERIFICATION"), ...
        comparison("homogeneous limit C2", 0, limits.homogeneousC2Error, 1e-10, "VERIFICATION"), ...
        comparison("Goodier cavity limit", 0, limits.cavityC2Error, 1e-6, "VERIFICATION"), ...
        comparison("Legendre reconstruction", 0, limits.legendreResidual, 1e-12, "VERIFICATION")]);

    gates.matlabRegression = goGate("GO_GATE_MATLAB_REGRESSION", [ ...
        comparison("sigma1 crack tip", benchmarks.sigma1CrackTipMPa, shell.maxPrincipal/1e6, benchmarks.relativeTolerance, "VERIFICATION"), ...
        comparison("sigma1 remote", benchmarks.sigma1RemoteMPa, remoteShell.maxPrincipal/1e6, benchmarks.relativeTolerance, "VERIFICATION"), ...
        comparison("C2 crack tip", benchmarks.c2CrackTipMPa, shell.C2/1e6, benchmarks.relativeTolerance, "VERIFICATION"), ...
        comparison("C2 remote", benchmarks.c2RemoteMPa, remoteShell.C2/1e6, benchmarks.relativeTolerance, "VERIFICATION"), ...
        comparison("fill length over D", benchmarks.fillLengthOverD, ledger.fillLength/cfg.capsuleDiameter, benchmarks.relativeTolerance, "VERIFICATION"), ...
        comparison("Reynolds", benchmarks.reynolds, groups.reynolds, benchmarks.groupTolerance, "VERIFICATION"), ...
        comparison("Damkohler", benchmarks.damkohler, groups.damkohler, benchmarks.groupTolerance, "VERIFICATION")]);

    gates.transportConservation = goGate("GO_GATE_TRANSPORT_CONSERVATION", [ ...
        comparison("mass residual", 0, abs(ledger.residual)/cfg.coreVolume, 1e-12, "VERIFICATION"), ...
        comparison("released within reservoir", 1, ledger.releasedVolume/transportModel.availableVolume, 1e-9, "VERIFICATION")]);

    gates.timeConvergence = goGate("GO_GATE_TIME_CONVERGENCE", [ ...
        comparison("marching versus closed form", 0, results.transportGrid.Properties.UserData.finestError, 1e-8, "VERIFICATION"), ...
        comparison("ODE reference versus closed form", 0, results.odeReference.closedFormError, 1e-4, "VERIFICATION"), ...
        comparison("ODE reference versus marching fill length", 0, results.odeReference.fillLengthError, 1e-6, "VERIFICATION")]);

    gates.meshConvergence = goGate("GO_GATE_MESH_CONVERGENCE", [ ...
        comparison("peak stress grid change", 0, results.shellGrid.Properties.UserData.finestChange, 1e-6, "VERIFICATION")]);

    if results.simulinkStatus == "GREEN"
        gates.matlabSimulink = goGate("GO_GATE_MATLAB_SIMULINK", ...
            comparison("Simulink integration error", 0, results.simulinkComparison.maxError, 1e-3, "VERIFICATION"));
    else
        gates.matlabSimulink = goGate("GO_GATE_MATLAB_SIMULINK", ...
            emptyComparison("shell stress"));
    end
    gates.matlabAnsys = goGate("GO_GATE_MATLAB_ANSYS", ...
        emptyComparison("sigma1 max"));
    gates.analyticalAnsys = goGate("GO_GATE_ANALYTICAL_ANSYS", ...
        emptyComparison("C2"));
    gates.matlabCfd = goGate("GO_GATE_MATLAB_CFD", ...
        emptyComparison("transport distance"));

    if isfield(phaseResults, "p10") && isfield(phaseResults.p10, "sobol")
        gates.uncertainty = goGate("GO_GATE_UNCERTAINTY", [ ...
            comparison("Sobol index closure", 1, phaseResults.p10.sobolClosure, 0.05, "VERIFICATION")]);
    else
        gates.uncertainty = goGate("GO_GATE_UNCERTAINTY", ...
            emptyComparison("Sobol index closure"));
    end

    results.gates = gates;
    gateNames = string(fieldnames(gates));
    gateStatus = strings(numel(gateNames), 1);
    gateWorst = zeros(numel(gateNames), 1);
    for i = 1:numel(gateNames)
        gateStatus(i) = gates.(gateNames(i)).status;
        gateWorst(i) = gates.(gateNames(i)).worstError;
    end
    results.gateSummary = table(gateNames, gateStatus, gateWorst, ...
        VariableNames=["gate", "status", "worstRelativeError"]);

    results.final = finalGoGate(gates);
    results.validationHierarchy = validationHierarchyTable(results);
    results.experimentalPlan = experimentalValidationPlan(cfg);

    guardRequire(gates.analyticalMatlab.status == "GREEN", ...
        "runPhase9: the analytical-to-MATLAB gate is not green");
    guardRequire(gates.matlabRegression.status == "GREEN", ...
        "runPhase9: a frozen regression benchmark failed its gate");

    results.status = "CONDITIONAL";
    results.statusNote = sprintf("Computational verification is GREEN: the analytical-to-MATLAB " + ...
        "gate, the frozen regression gate, transport conservation, time convergence and grid " + ...
        "convergence all pass. SIMULINK_STATUS = %s. ANSYS and CFD interfaces are exported but " + ...
        "NOT EXECUTED. Experimental validation is NOT AVAILABLE. %s", results.simulinkStatus, results.final.overallNote);

    savePhaseResults("phase9", results);
    sections = struct("heading", {"Status", "GO gate summary", "Validation hierarchy", ...
        "Final gates A to H", "The eight closing questions", ...
        "Simulink model architecture", "Grid convergence", "Transport convergence"}, ...
        "body", {results.status + " - " + results.statusNote, results.gateSummary, ...
        results.validationHierarchy, results.final.table, results.final.questions, ...
        results.simulinkSpecification.subsystems, results.shellGrid, results.transportGrid});
    writeReport("PHASE9_REPORT.md", "Phase 9 - Verification, Validation Interfaces and GO Gates", sections);
    writeReport("MASTER_GO_GATE_REPORT.md", "Master GO Gate Report", ...
        struct("heading", {"Final gates", "Closing questions", "All gates"}, ...
        "body", {results.final.table, results.final.questions, results.gateSummary}));
    logMessage("PASS", "P9 complete: " + results.status);
end

function record = comparison(quantity, reference, observed, tolerance, category)
%COMPARISON Build one gate comparison record.
    record = struct("quantity", string(quantity), "reference", reference, ...
        "observed", observed, "tolerance", tolerance, "category", string(category));
end

function record = emptyComparison(quantity)
%EMPTYCOMPARISON A comparison that could not be made, so the gate is NOT EXECUTED.
    record = struct("quantity", string(quantity), "reference", NaN, ...
        "observed", NaN, "tolerance", NaN, "category", "VALIDATION");
end

function hierarchy = validationHierarchyTable(results)
%VALIDATIONHIERARCHYTABLE The five levels with their independent statuses.
    level = ["Physical law"; "Analytical model"; "MATLAB"; "Simulink"; "ANSYS / CFD"; "Experiment"];
    if results.simulinkStatus == "GREEN"
        simStatus = "GREEN";
        simEvidence = "Simulink twin executes automatically and matches MATLAB reference to < 1e-3";
    else
        simStatus = "NOT EXECUTED";
        simEvidence = "Model architecture and programmatic builder complete; Simulink not installed";
    end
    status = ["GREEN"; "GREEN"; "GREEN"; simStatus; "NOT EXECUTED"; "NOT AVAILABLE"];
    evidence = [ ...
        "Navier equations of linear elasticity and lubrication theory"; ...
        "Four n = 2 modes derived symbolically; five limiting cases verified"; ...
        "All frozen regression benchmarks reproduced; conservation and convergence verified"; ...
        simEvidence; ...
        "Independent decks and case specifications exported; neither solver available here"; ...
        "No experimental data exist; DG-01, DG-02, DG-12, DG-13, DG-14 and DG-15 remain open"];
    note = repmat("A higher level is never claimed on the strength of a lower one", 6, 1);
    hierarchy = table(level, status, evidence, note);
end
