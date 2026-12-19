function master = runAllPhases(options)
%RUNALLPHASES Execute Phase 0 through Phase 10 with dependency checks.
%   MASTER = RUNALLPHASES() runs the whole programme in order and stops at the
%   first phase that fails, naming the phase and the cause. A failed phase never
%   allows a later one to run on its output.
%
%   Ordering note. Phase 9 evaluates the verification gates, which need nothing
%   from Phase 10. The uncertainty gate does need Phase 10, so after Phase 10
%   completes the final master gate is reassembled with that evidence in place
%   and the master report is rewritten. The phase numbering is therefore
%   preserved and no gate is graded on evidence that did not exist when it ran.
%
%   Options
%     Config          a ProjectConfig, so the whole programme can be re-run at
%                     a different Monte Carlo sample size or resolution
%     SkipTests       skip the verification suite (not recommended)
%     GenerateFigures render every figure the executed results support
%     GenerateAnimations render the animation set from the executed results
    arguments
        options.Config (1,1) ProjectConfig = ProjectConfig()
        options.SkipTests (1,1) logical = false
        options.GenerateFigures (1,1) logical = true
        options.GenerateAnimations (1,1) logical = true
    end
    cfg = options.Config;
    projectPaths();
    startTime = tic;
    logMessage("PHASE", "================ RUN START ================");
    logMessage("INFO", sprintf("Configuration %s, Monte Carlo N = %g, seed %d, full resolution %s", ...
        cfg.configId, cfg.mcN, cfg.seed, string(cfg.fullResolution)));

    master.config = cfg;
    master.startedAt = string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));

    if ~options.SkipTests
        master.tests = runAllTests(Config=cfg);
        if ~all(master.tests.passed)
            failed = master.tests.name(~master.tests.passed);
            master.status = "TESTS FAILED";
            master.failure = "Verification suite failed: " + strjoin(failed, ", ");
            logMessage("FAIL", master.failure);
            error("SHM:testsFailed", "%s", master.failure);
        end
    end

    phaseFunctions = {@runPhase0, @runPhase1, @runPhase2, @runPhase3, @runPhase4, ...
        @runPhase5, @runPhase6, @runPhase7, @runPhase8};
    phaseKeys = ["p0", "p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"];
    for i = 1:numel(phaseFunctions)
        key = phaseKeys(i);
        try
            master.(key) = phaseFunctions{i}(cfg);
        catch err
            master.status = "PHASE FAILED";
            master.failedPhase = upper(key);
            master.failure = sprintf("PHASE FAILED at %s: %s", upper(key), err.message);
            logMessage("FAIL", master.failure);
            savePhaseResults("master", master);
            rethrow(err);
        end
        checkDependency(master, key);
    end

    try
        master.p9 = runPhase9(cfg);
    catch err
        master.status = "PHASE FAILED";
        master.failedPhase = "P9";
        master.failure = sprintf("PHASE FAILED at P9: %s", err.message);
        logMessage("FAIL", master.failure);
        savePhaseResults("master", master);
        rethrow(err);
    end

    try
        master.p10 = runPhase10(cfg);
    catch err
        master.status = "PHASE FAILED";
        master.failedPhase = "P10";
        master.failure = sprintf("PHASE FAILED at P10: %s", err.message);
        logMessage("FAIL", master.failure);
        savePhaseResults("master", master);
        rethrow(err);
    end

    % Reassemble the final gate now that the uncertainty evidence exists.
    gates = master.p9.gates;
    gates.uncertainty = goGate("GO_GATE_UNCERTAINTY", [ ...
        struct("quantity", "Sobol first-order closure", "reference", 1, ...
            "observed", master.p10.sobolClosure, "tolerance", 1, "category", "VERIFICATION"), ...
        struct("quantity", "Sobol total-order closure", "reference", 1, ...
            "observed", sum(master.p10.sobol.totalOrder), "tolerance", 1.5, "category", "VERIFICATION")]);
    master.gates = gates;
    master.final = finalGoGate(gates);
    writeReport("MASTER_GO_GATE_REPORT.md", "Master GO Gate Report", ...
        struct("heading", {"Final gates A to H", "The eight closing questions", ...
            "Validation hierarchy", "All gates"}, ...
        "body", {master.final.table, master.final.questions, ...
            master.p9.validationHierarchy, master.p9.gateSummary}));

    master.phaseStatus = collectPhaseStatus(master);
    master.elapsedSeconds = toc(startTime);
    master.status = "COMPLETE";
    master.finishedAt = string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));

    if options.GenerateFigures
        master.figures = generateAllFigures(master);
    end
    if options.GenerateAnimations
        master.animations = generateAnimations(master);
    end

    writeMasterReports(master);
    savePhaseResults("master", master);
    logMessage("PASS", sprintf("================ RUN COMPLETE in %.1f s ================", ...
        master.elapsedSeconds));
    disp(master.phaseStatus);
    fprintf("\n%s\n", master.final.overallNote);
end

function checkDependency(master, key)
%CHECKDEPENDENCY Confirm the phase produced a usable status before continuing.
    result = master.(key);
    guardRequire(isfield(result, "status"), ...
        sprintf("PHASE FAILED at %s: no status returned", upper(key)));
    guardRequire(~ismember(result.status, ["BLOCKED", "RED"]), ...
        sprintf("PHASE FAILED at %s: status %s blocks every dependent phase", ...
        upper(key), result.status));
end

function statusTable = collectPhaseStatus(master)
%COLLECTPHASESTATUS Assemble the phase status board.
    keys = ["p0", "p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8", "p9", "p10"];
    phase = strings(numel(keys), 1);
    status = strings(numel(keys), 1);
    symbol = strings(numel(keys), 1);
    note = strings(numel(keys), 1);
    for i = 1:numel(keys)
        result = master.(keys(i));
        phase(i) = upper(keys(i));
        status(i) = result.status;
        symbol(i) = statusSymbol(result.status);
        if isfield(result, "statusNote")
            note(i) = extractBefore(result.statusNote + " ", min(160, strlength(result.statusNote) + 1));
        else
            note(i) = "";
        end
    end
    statusTable = table(phase, symbol, status, note);
end

function symbol = statusSymbol(status)
%STATUSSYMBOL Map a phase status to its board symbol.
    switch status
        case "GREEN"
            symbol = "CLOSED";
        case "CONDITIONAL"
            symbol = "CLOSED WITH CONDITIONALITY";
        case "OPEN"
            symbol = "OPEN";
        case "BLOCKED"
            symbol = "BLOCKED";
        otherwise
            symbol = "NOT EXECUTED";
    end
end

function writeMasterReports(master)
%WRITEMASTERREPORTS Emit the master validation, limitations and parameter files.
    writeReport("MASTER_VALIDATION_REPORT.md", "Master Validation Report", ...
        struct("heading", {"Phase status", "Validation hierarchy", "Gate summary", "Closing questions"}, ...
        "body", {master.phaseStatus, master.p9.validationHierarchy, ...
            master.p9.gateSummary, master.final.questions}));

    if isfield(master.p9, 'simulinkStatus') && master.p9.simulinkStatus == "GREEN"
        simulinkLimitation = "Simulink model architecture and programmatic builder are complete and the digital twin has been verified against the MATLAB reference. However, real-time hardware-in-the-loop tests remain out of scope.";
    else
        simulinkLimitation = "Simulink is not installed in this environment. The model architecture and its programmatic builder are complete and the comparison script is in place, but no simulation has been run and no MATLAB-versus-Simulink agreement is claimed.";
    end

    limitations = [ ...
        "Shell strength sigma0 (DG-01) and Weibull modulus m (DG-02) are unmeasured, so every rupture probability in this project is a sensitivity band, never a prediction. The Sobol analysis shows m carries the largest total-order influence, which makes it the decisive experiment."; ...
        "DCPD viscosity (DG-14), surface tension (DG-12) and contact angle (DG-13) have no primary experimental source, so every transport number is a working point inside an admissible interval."; ...
        "Shell thickness statistics rest on a single SEM measurement (DG-15); the thickness spread and its correlation with diameter are user-supplied sensitivity inputs and are not calibrated."; ...
        "The capsule diameter distribution SHAPE is a modelling assumption. Families with identical mean and CV differ by more than thirty percent in the far tail."; ...
        "Healing coverage is a volume-filling upper bound. Cure conversion is blocked for lack of kinetics evidence, so a filled crack is not a healed crack and coverage is not healing efficiency."; ...
        simulinkLimitation; ...
        "ANSYS and CFD interfaces are exported but neither solver is available here, so no independent numerical validation exists."; ...
        "No experimental data exist. Nothing in this project is experimentally validated."; ...
        "Mode-I loading only. Mixed-mode crack-capsule interaction is out of scope in this version."; ...
        "The asymptotic crack-tip field is used as the capsule far field. At the configured standoff the capsule lies outside a conservatively drawn K-dominant annulus, which is reported rather than assumed away."];
    writeReport("MASTER_LIMITATIONS_REPORT.md", "Master Limitations Report", ...
        struct("heading", "Declared limitations", ...
        "body", strjoin("- " + limitations, [newline newline])));

    evidence = parameterEvidenceTable();
    writetable(evidence, fullfile(projectRoot(), "docs", "MASTER_PARAMETER_TABLE.csv"));
    writetable(master.p9.gateSummary, fullfile(projectRoot(), "docs", "MASTER_VALIDATION_TABLE.csv"));
    writetable(master.phaseStatus, fullfile(projectRoot(), "docs", "MASTER_PHASE_STATUS.csv"));
end
