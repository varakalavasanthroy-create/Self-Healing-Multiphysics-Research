function results = runPhase1(cfg)
%RUNPHASE1 Materials.
%   RESULTS = RUNPHASE1(CFG) assembles and validates the epoxy, PMMA and core
%   material records, reports the healing-agent fluid property status with DCPD
%   and TETA kept strictly separate, checks the DCPD physical-state gate at the
%   operating temperature, and runs a local material sensitivity study.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P1  materials");
    results.phase = "P1";
    results.configId = cfg.configId;

    results.epoxy = getMaterialProperties("epoxy", cfg);
    results.pmma = getMaterialProperties("pmma", cfg);
    results.core = getMaterialProperties("core", cfg);
    results.epoxyCheck = validateMaterial(results.epoxy);
    results.pmmaCheck = validateMaterial(results.pmma);
    results.coreCheck = validateMaterial(results.core);

    results.fluidStatus = fluidPropertyStatus();
    [results.dcpdState, results.dcpdCanFlow] = dcpdPhysicalState(cfg.temperature, Grade=cfg.fluidGrade, PhaseState=cfg.fluidPhaseState);

    material = ["epoxy"; "pmma"; "core"];
    E = [results.epoxy.E; results.pmma.E; results.core.E];
    nu = [results.epoxy.nu; results.pmma.nu; results.core.nu];
    K = [results.epoxy.K; results.pmma.K; results.core.K];
    G = [results.epoxy.G; results.pmma.G; results.core.G];
    rho = [results.epoxy.rho; results.pmma.rho; results.core.rho];
    tier = [results.epoxy.tier; results.pmma.tier; results.core.tier];
    results.summary = table(material, E, nu, K, G, rho, tier);

    results.sensitivity = materialSensitivity(cfg);

    unusable = sum(~results.fluidStatus.usable);
    results.status = "CONDITIONAL";
    results.statusNote = sprintf("Elastic records verified against the elastic " + ...
        "identities to machine precision. %d of %d healing-agent fluid properties " + ...
        "are NOT AVAILABLE and carry admissible intervals only, so every transport " + ...
        "result downstream is a working point with a sensitivity band, not a " + ...
        "prediction. DCPD at %.2f K is %s.", unusable, height(results.fluidStatus), ...
        cfg.temperature, results.dcpdState);

    logMessage("INFO", sprintf("peak shell stress most sensitive to %s (d ln sigma1 / d ln p = %.3f)", ...
        results.sensitivity.parameter(1), results.sensitivity.relativeSensitivity(1)));
    savePhaseResults("phase1", results);
    writePhase1Report(results);
    logMessage("PASS", "P1 complete: " + results.status);
end

function writePhase1Report(results)
%WRITEPHASE1REPORT Emit PHASE1_REPORT.md.
    sections = struct( ...
        "heading", {"Status", "Elastic material records", "Healing-agent fluid property status", ...
                    "Local material sensitivity of peak shell stress"}, ...
        "body", {results.status + " - " + results.statusNote, results.summary, ...
                 results.fluidStatus, results.sensitivity});
    writeReport("PHASE1_REPORT.md", "Phase 1 - Materials", sections);
end
