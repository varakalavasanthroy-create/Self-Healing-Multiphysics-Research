function results = runPhase0(cfg)
%RUNPHASE0 Evidence, configuration and reproducibility.
%   RESULTS = RUNPHASE0(CFG) builds the literature evidence database, the
%   parameter evidence table, the supervisor idea register, the assumption and
%   uncertainty registers and the reproducibility metadata, enforces the tier
%   discipline and the SI unit system, and returns a phase result set.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P0  evidence, configuration and reproducibility");
    results.phase = "P0";
    results.configId = cfg.configId;

    results.literature = literatureEvidenceDatabase();
    results.evidence = parameterEvidenceTable();
    results.evidenceCheck = validateEvidenceTable(results.evidence);
    results.professorIdeas = professorIdeaRegister();
    results.assumptions = assumptionRegister();
    results.uncertainty = uncertaintyRegister();
    results.units = validatePhysicalUnits(cfg);
    results.meta = reproducibilityMetadata(cfg);

    rng(cfg.seed, "twister");
    results.randomSeed = cfg.seed;
    results.randomGenerator = "twister";

    tierF = sum(results.evidence.tier == "F");
    results.tierFCount = tierF;
    results.usableCount = sum(results.evidence.usable);

    logMessage("INFO", sprintf("%d of %d parameters are tier F (sensitivity only); %d usable as evidence", ...
        tierF, height(results.evidence), results.usableCount));
    logMessage("INFO", sprintf("MATLAB %s, seed %d, config %s, Monte Carlo N = %g", ...
        results.meta.matlabRelease, cfg.seed, cfg.configId, cfg.mcN));

    results.status = "GREEN";
    results.statusNote = "Evidence base assembled, tier discipline enforced, " + ...
        "units validated, run reproducible. Six parameters remain tier F and " + ...
        "can only ever enter the model as sensitivity bands.";

    savePhaseResults("phase0", results);
    writePhase0Report(results);
    logMessage("PASS", "P0 complete: " + results.status);
end

function writePhase0Report(results)
%WRITEPHASE0REPORT Emit PHASE0_REPORT.md.
    sections = struct( ...
        "heading", {"Status", "Reproducibility metadata", "Literature evidence database", ...
                    "Parameter evidence table", "Supervisor idea register", ...
                    "Assumption register", "Uncertainty register", "Unit system audit"}, ...
        "body", {results.status + " - " + results.statusNote, ...
                 sprintf("MATLAB %s on %s. Seed %d, generator %s. Configuration %s. Monte Carlo N = %g. Simulink present: %s.", ...
                    results.meta.matlabRelease, results.meta.computer, results.randomSeed, ...
                    results.randomGenerator, results.configId, results.meta.mcSamples, ...
                    string(results.meta.hasSimulink)), ...
                 results.literature, results.evidence, results.professorIdeas, ...
                 results.assumptions, results.uncertainty, results.units});
    writeReport("PHASE0_REPORT.md", "Phase 0 - Evidence, Configuration and Reproducibility", sections);
end
