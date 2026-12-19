function interface = ansysInterface(cfg, options)
%ANSYSINTERFACE Export an independent ANSYS model and import its results.
%   INTERFACE = ANSYSINTERFACE(CFG) writes an APDL input deck that builds the
%   capsule-in-matrix model from GEOMETRY, MATERIAL PROPERTIES and LOADING only,
%   together with a mesh convergence study, and reads back any results file that
%   ANSYS has produced.
%
%   Independence. The deck contains NO MATLAB stress values. ANSYS is required
%   to build the physical model and solve it on its own; importing MATLAB
%   stresses and displaying them would make the comparison circular and would
%   validate nothing. What crosses the interface outwards is geometry, material
%   properties, boundary conditions and mesh controls; what crosses inwards is
%   ANSYS's own solution.
%
%   Status. This retained legacy deck is UNVERIFIED. File presence cannot
%   establish readiness or validation. Use framework/ansys for new benchmarks.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.OutputDir (1,1) string = fullfile(projectRoot(), "ANSYS")
        options.ResultsFile (1,1) string = fullfile(projectRoot(), "ANSYS", "ansys_results.csv")
        options.MeshLevels (1,:) string = ["coarse", "medium", "fine", "very-fine"]
        options.ElementSizeFactors (1,:) double = [0.40, 0.20, 0.10, 0.05]
    end
    if ~isfolder(options.OutputDir)
        mkdir(options.OutputDir);
    end
    deckFile = fullfile(options.OutputDir, "self_healing_capsule.inp");
    writeApdlDeck(deckFile, cfg, options);
    interface.deckFile = string(deckFile);
    interface.feaReady = false;
    interface.templateStatus = "UNVERIFIED TEMPLATE - DO NOT USE FOR VALIDATION";

    parameterName = ["matrixE"; "matrixNu"; "shellE"; "shellNu"; "coreBulkModulus"; ...
        "capsuleOuterRadius"; "capsuleInnerRadius"; "crackTipDistance"; "stressIntensity"; ...
        "remoteStress"];
    parameterValue = [cfg.matrixE; cfg.matrixNu; cfg.shellE; cfg.shellNu; ...
        cfg.coreBulkModulus; cfg.capsuleOuterRadius; cfg.capsuleInnerRadius; ...
        cfg.crackTipDistance; cfg.stressIntensity; cfg.remoteStress];
    parameterUnit = ["Pa"; "-"; "Pa"; "-"; "Pa"; "m"; "m"; "m"; "Pa*sqrt(m)"; "Pa"];
    interface.exportedParameters = table(parameterName, parameterValue, parameterUnit);

    meshLevel = options.MeshLevels(:);
    elementSizeFactor = options.ElementSizeFactors(:);
    interface.meshPlan = table(meshLevel, elementSizeFactor);

    if isfile(options.ResultsFile)
        interface.results = readtable(options.ResultsFile);
        interface.feaValidated = false;
        interface.resultsPresent = true;
        interface.numericallyVerified = false;
        interface.physicallyValidated = false;
        interface.status = "RESULTS PRESENT - NOT VALIDATED";
        interface.reason = "Imported data require schema, units, provenance, convergence and pre-registered discrepancy checks.";
    else
        interface.results = table();
        interface.feaValidated = false;
        interface.status = "NOT AVAILABLE";
        interface.reason = "No ANSYS results file is present; independent structural comparison is NOT EXECUTED. " + ...
            "This legacy deck is unverified; use framework/ansys generated benchmarks and result checks.";
    end
    interface.expectedColumns = ["mesh_level"; "element_count"; "sigma1_max_Pa"; ...
        "sigma_m_Pa"; "C0_Pa"; "C2_Pa"; "peak_theta_deg"; "peak_radius_over_b"];
end

function writeApdlDeck(deckFile, cfg, options)
%WRITEAPDLDECK Emit the ANSYS Mechanical APDL input deck.
    fid = fopen(deckFile, "w");
    guardRequire(fid > 0, "ansysInterface: cannot open the deck file for writing");
    cleanup = onCleanup(@() fclose(fid));
    fprintf(fid, "! ------------------------------------------------------------------\n");
    fprintf(fid, "! Self-healing microcapsule: INDEPENDENT ANSYS structural model\n");
    fprintf(fid, "! Generated %s from configuration %s\n", ...
        string(datetime("now", Format="uuuu-MM-dd HH:mm:ss")), cfg.configId);
    fprintf(fid, "! This deck contains GEOMETRY, MATERIALS and LOADING only.\n");
    fprintf(fid, "! It contains NO MATLAB stress results. ANSYS must solve the model\n");
    fprintf(fid, "! independently; importing MATLAB stresses would make the comparison\n");
    fprintf(fid, "! circular and would validate nothing.\n");
    fprintf(fid, "! ------------------------------------------------------------------\n\n");
    fprintf(fid, "/CLEAR\n/PREP7\n\n");

    fprintf(fid, "! --- parameters (SI: m, Pa) ---\n");
    fprintf(fid, "Ro   = %.12e     ! capsule outer radius, m\n", cfg.capsuleOuterRadius);
    fprintf(fid, "Ri   = %.12e     ! core radius, m\n", cfg.capsuleInnerRadius);
    fprintf(fid, "Dist = %.12e     ! capsule standoff from the crack tip, m\n", cfg.crackTipDistance);
    fprintf(fid, "Rdom = %.12e     ! outer domain radius, m\n", 40*cfg.capsuleOuterRadius);
    fprintf(fid, "KI   = %.12e     ! applied stress intensity, Pa*sqrt(m)\n", cfg.stressIntensity);
    fprintf(fid, "Sinf = %.12e     ! remote tension load case, Pa\n\n", cfg.remoteStress);

    fprintf(fid, "! --- materials ---\n");
    fprintf(fid, "MP,EX,1,%.12e\nMP,PRXY,1,%.12e   ! 1 epoxy matrix\n", cfg.matrixE, cfg.matrixNu);
    fprintf(fid, "MP,EX,2,%.12e\nMP,PRXY,2,%.12e   ! 2 PMMA shell\n", cfg.shellE, cfg.shellNu);
    fprintf(fid, "! 3 healing-agent core: inviscid liquid, modelled as a nearly\n");
    fprintf(fid, "!   incompressible low-shear solid with matching bulk modulus K = %.4e Pa\n", ...
        cfg.coreBulkModulus);
    fprintf(fid, "MP,EX,3,%.12e\nMP,PRXY,3,%.12e\n\n", 3*cfg.coreBulkModulus*(1 - 2*0.4999), 0.4999);

    fprintf(fid, "! --- axisymmetric geometry: core, shell and surrounding matrix ---\n");
    fprintf(fid, "ET,1,PLANE183\nKEYOPT,1,3,1      ! axisymmetric\n");
    fprintf(fid, "CYL4,0,0,0,0,Ri,90\n");
    fprintf(fid, "CYL4,0,0,Ri,0,Ro,90\n");
    fprintf(fid, "CYL4,0,0,Ro,0,Rdom,90\n");
    fprintf(fid, "AOVLAP,ALL\nNUMCMP,AREA\n\n");

    fprintf(fid, "! --- mesh convergence study ---\n");
    for i = 1:numel(options.MeshLevels)
        fprintf(fid, "! level %s: element size factor %.3f\n", ...
            options.MeshLevels(i), options.ElementSizeFactors(i));
        fprintf(fid, "ESIZE,Ro*%.4f\n", options.ElementSizeFactors(i));
    end
    fprintf(fid, "! Re-run this deck once per level and record element count and peak stress.\n");
    fprintf(fid, "ESIZE,Ro*%.4f\nAMESH,ALL\n\n", options.ElementSizeFactors(end));

    fprintf(fid, "! --- loading: far-field state applied on the outer boundary ---\n");
    fprintf(fid, "! Crack-plane state ahead of a Mode-I tip at distance Dist:\n");
    fprintf(fid, "!   p = KI/sqrt(2*pi*Dist), sigma_xx = sigma_yy = p, sigma_zz = 2*nu*p\n");
    fprintf(fid, "p_far = KI/SQRT(2*3.14159265358979*Dist)\n");
    fprintf(fid, "SFA,ALL,1,PRES,-p_far\n");
    fprintf(fid, "! Symmetry on the axis and the equatorial plane\n");
    fprintf(fid, "DL,ALL,,SYMM\n\n");

    fprintf(fid, "/SOLU\nANTYPE,STATIC\nNLGEOM,OFF\nSOLVE\nFINISH\n\n");
    fprintf(fid, "/POST1\nSET,LAST\n");
    fprintf(fid, "! Report, for each mesh level: element count, peak first principal\n");
    fprintf(fid, "! stress in the shell, its angular and radial location, the mean\n");
    fprintf(fid, "! normal traction C0 and the n=2 amplitude C2 on the outer surface.\n");
    fprintf(fid, "! Write them to %s with the columns\n", "ansys_results.csv");
    fprintf(fid, "!   mesh_level,element_count,sigma1_max_Pa,sigma_m_Pa,C0_Pa,C2_Pa,peak_theta_deg,peak_radius_over_b\n");
    fprintf(fid, "FINISH\n");
end
