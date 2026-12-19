function interface = cfdInterface(cfg, options)
%CFDINTERFACE Export an independent CFD transport case and import its results.
%   INTERFACE = CFDINTERFACE(CFG) writes a solver-neutral case specification for
%   the healing-agent transport problem: the tapered crack geometry, the fluid
%   properties with their admissible intervals, the wetting condition, the
%   release boundary condition and the quantities the CFD run must report.
%
%   Independence. The specification defines the PHYSICAL PROBLEM, not the
%   answer. No MATLAB transport result appears in it. The CFD run must produce
%   transport distance, transport time, flow rate, pressure, velocity, released
%   volume and a mass-conservation residual from its own solution.
%
%   Fluid properties are exported as INTERVALS, not single values, because
%   viscosity (DG-14), surface tension (DG-12) and contact angle (DG-13) are
%   unmeasured. A CFD run at one arbitrary point inside those intervals would
%   produce a precise number with no more evidential weight than the interval.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.OutputDir (1,1) string = fullfile(projectRoot(), "CFD")
        options.ResultsFile (1,1) string = fullfile(projectRoot(), "CFD", "cfd_results.csv")
    end
    if ~isfolder(options.OutputDir)
        mkdir(options.OutputDir);
    end
    crack = crackGeometry(cfg);

    caseFile = fullfile(options.OutputDir, "transport_case.json");
    caseSpec = struct();
    caseSpec.generated = string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));
    caseSpec.configId = cfg.configId;
    caseSpec.units = "SI: m, Pa, s, kg/m^3, Pa*s, N/m";
    caseSpec.geometry = struct("profile", "w(x) = k*sqrt(x)", ...
        "apertureScale", cfg.crackApertureScale, "frontStart", cfg.crackFrontStart, ...
        "mouthPosition", cfg.crackMouthPosition, "depth", cfg.crackDepth, ...
        "apertureAtFrontStart", crack.w0, "apertureAtMouth", crack.wL);
    caseSpec.fluid = struct( ...
        "viscosityInterval", [3e-3, 15e-3], "viscosityStatus", "NOT AVAILABLE (DG-14)", ...
        "surfaceTensionInterval", [30e-3, 35e-3], "surfaceTensionStatus", "NOT AVAILABLE (DG-12)", ...
        "contactAngleIntervalDeg", [10, 30], "contactAngleStatus", "NOT AVAILABLE (DG-13)", ...
        "density", cfg.fluidRho, "workingPointNote", ...
        "Working-point values are interval centres for a deterministic run only");
    caseSpec.boundaryConditions = struct( ...
        "inlet", "finite reservoir of volume " + string(cfg.coreVolume) + " m^3 released at x = frontStart", ...
        "walls", "no slip on both crack faces", ...
        "front", "free surface with Young-Laplace capillary pressure", ...
        "outlet", "the front is internal; integration stops when the reservoir is spent");
    caseSpec.requiredOutputs = ["transport_distance_m", "transport_time_s", ...
        "flow_rate_m3_per_s", "front_pressure_Pa", "front_velocity_m_per_s", ...
        "released_volume_m3", "mass_residual_m3"];
    caseSpec.regimeExpectation = struct("reynolds", "much less than 1, Stokes lubrication", ...
        "bond", "much less than 1e-2, gravity negligible", ...
        "note", "Stated so the CFD run can be checked for regime consistency, NOT to prescribe its answer");

    fid = fopen(caseFile, "w");
    guardRequire(fid > 0, "cfdInterface: cannot open the case file for writing");
    cleanup = onCleanup(@() fclose(fid));
    fprintf(fid, "%s\n", jsonencode(caseSpec, PrettyPrint=true));
    clear cleanup

    interface.caseFile = string(caseFile);
    interface.caseSpecification = caseSpec;
    interface.caseSpecificationWritten = true;
    interface.cfdReady = false;
    interface.templateStatus = "SPECIFICATION ONLY - SOLVER SETUP AND VERIFICATION REQUIRED";
    if isfile(options.ResultsFile)
        interface.results = readtable(options.ResultsFile);
        interface.cfdValidated = false;
        interface.resultsPresent = true;
        interface.numericallyVerified = false;
        interface.physicallyValidated = false;
        interface.status = "RESULTS PRESENT - NOT VALIDATED";
        interface.reason = "Imported data require schema, units, provenance, convergence and pre-registered discrepancy checks.";
    else
        interface.results = table();
        interface.cfdValidated = false;
        interface.status = "NOT AVAILABLE";
        interface.reason = "No CFD results file is present. No CFD solver is available in " + ...
            "this environment, so the independent transport validation has NOT been " + ...
            "executed. The case specification is ready to run elsewhere.";
    end
end
