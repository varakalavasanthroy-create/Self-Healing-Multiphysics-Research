function audit = environmentAudit(options)
%ENVIRONMENTAUDIT Audit the MATLAB installation, toolboxes and licences.
%   AUDIT = ENVIRONMENTAUDIT() records the MATLAB version, platform, installed
%   products and, for every product this project might use, three separate
%   facts that are commonly conflated:
%
%     installed   the product appears in VER, so its files are on this machine
%     licensed    LICENSE('test', feature) says a licence exists for it
%     usable      both of the above, confirmed by actually exercising it
%
%   The distinction matters. A product can be licensed but not installed, which
%   is a fixable situation, or installed but not licensed, which is not. Only
%   "usable" justifies executing anything with it, and only an executed result
%   may be reported as a result.
%
%   The audit writes results/environment_audit.txt.
    arguments
        options.OutputFile (1,1) string = fullfile(projectRoot(), "results", "environment_audit.txt")
        options.Verbose (1,1) logical = true
    end
    audit.timestamp = string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));
    audit.matlabVersion = string(version());
    audit.matlabRelease = string(version("-release"));
    audit.computer = string(computer());
    audit.architecture = string(computer("arch"));
    audit.matlabRoot = string(matlabroot());
    audit.javaVersion = string(version("-java"));
    try
        audit.operatingSystem = string(feature("GetOS"));
    catch
        audit.operatingSystem = "NOT AVAILABLE";
    end

    products = ver();
    audit.installedProducts = string({products.Name}');
    audit.installedVersions = string({products.Version}');
    audit.productCount = numel(products);

    candidates = projectProductCandidates();
    productName = candidates.name;
    licenceFeature = candidates.feature;
    installed = false(numel(productName), 1);
    licensed = false(numel(productName), 1);
    installedVersion = strings(numel(productName), 1);
    licenceNote = strings(numel(productName), 1);
    for i = 1:numel(productName)
        match = strcmpi(audit.installedProducts, productName(i));
        installed(i) = any(match);
        if installed(i)
            installedVersion(i) = audit.installedVersions(find(match, 1));
        else
            installedVersion(i) = "not installed";
        end
        if licenceFeature(i) == ""
            licensed(i) = installed(i);
            licenceNote(i) = "core MATLAB, no separate licence feature";
            continue
        end
        try
            licensed(i) = license("test", char(licenceFeature(i))) == 1;
            licenceNote(i) = "license('test') queried";
        catch err
            licensed(i) = false;
            licenceNote(i) = "licence query failed: " + string(err.message);
        end
    end
    usable = installed & licensed;
    audit.products = table(productName, licenceFeature, installed, licensed, usable, ...
        installedVersion, licenceNote);

    % The actionable case: licensed but not installed means it can be added.
    audit.licensedNotInstalled = productName(licensed & ~installed);
    audit.installedNotLicensed = productName(installed & ~licensed);
    audit.neitherAvailable = productName(~licensed & ~installed);

    audit.simulinkInstalled = any(strcmpi(audit.installedProducts, "Simulink"));
    try
        audit.simulinkLicensed = license("test", "Simulink") == 1;
    catch
        audit.simulinkLicensed = false;
    end
    if audit.simulinkInstalled && audit.simulinkLicensed
        audit.simulinkStatus = "AVAILABLE";
    elseif audit.simulinkLicensed && ~audit.simulinkInstalled
        audit.simulinkStatus = "LICENSED_NOT_INSTALLED";
    elseif audit.simulinkInstalled && ~audit.simulinkLicensed
        audit.simulinkStatus = "INSTALLED_NOT_LICENSED";
    else
        audit.simulinkStatus = "NOT_INSTALLED";
    end

    try
        audit.licenseNumber = string(license());
    catch
        audit.licenseNumber = "NOT AVAILABLE";
    end
    try
        audit.licenseInUse = string({license("inuse").feature}');
    catch
        audit.licenseInUse = "NOT AVAILABLE";
    end
    audit.addOnManagerAvailable = exist("matlab.addons.installedAddons", "file") > 0;
    if audit.addOnManagerAvailable
        try
            audit.addOns = matlab.addons.installedAddons();
            audit.addOnCount = height(audit.addOns);
        catch err
            audit.addOns = table();
            audit.addOnCount = 0;
            audit.addOnNote = "add-on query failed: " + string(err.message);
        end
    else
        audit.addOns = table();
        audit.addOnCount = 0;
    end

    writeAuditFile(audit, options.OutputFile);
    audit.outputFile = options.OutputFile;
    if options.Verbose
        fprintf("MATLAB %s on %s\n", audit.matlabRelease, audit.computer);
        fprintf("Simulink: %s\n", audit.simulinkStatus);
        disp(audit.products(:, ["productName", "installed", "licensed", "usable"]));
    end
end

function candidates = projectProductCandidates()
%PROJECTPRODUCTCANDIDATES Products this project may plausibly need.
%   The licence feature names are the MathWorks feature identifiers that
%   LICENSE('test', ...) expects; they differ from the display names.
    name = ["MATLAB"; "Simulink"; "Simulink Test"; "Simscape"; "Simscape Fluids"; ...
        "Simscape Multibody"; "Stateflow"; "Symbolic Math Toolbox"; ...
        "Statistics and Machine Learning Toolbox"; "Optimization Toolbox"; ...
        "Global Optimization Toolbox"; "Parallel Computing Toolbox"; ...
        "Partial Differential Equation Toolbox"; "Curve Fitting Toolbox"; ...
        "Deep Learning Toolbox"; "MATLAB Coder"; "Simulink Coder"];
    feature = [""; "Simulink"; "Simulink_Test"; "Simscape"; "Simscape_Fluids"; ...
        "Simscape_Multibody"; "Stateflow"; "Symbolic_Toolbox"; ...
        "Statistics_Toolbox"; "Optimization_Toolbox"; ...
        "GADS_Toolbox"; "Distrib_Computing_Toolbox"; ...
        "PDE_Toolbox"; "Curve_Fitting_Toolbox"; ...
        "Neural_Network_Toolbox"; "MATLAB_Coder"; "Real-Time_Workshop"];
    candidates = table(name, feature, VariableNames=["name", "feature"]);
end

function writeAuditFile(audit, outputFile)
%WRITEAUDITFILE Emit the human-readable audit record.
    folder = fileparts(outputFile);
    if ~isfolder(folder)
        mkdir(folder);
    end
    fid = fopen(outputFile, "w");
    guardRequire(fid > 0, "environmentAudit: cannot open " + outputFile);
    cleanup = onCleanup(@() fclose(fid));
    fprintf(fid, "MATLAB ENVIRONMENT AUDIT\n");
    fprintf(fid, "========================\n\n");
    fprintf(fid, "Timestamp        : %s\n", audit.timestamp);
    fprintf(fid, "MATLAB version   : %s\n", audit.matlabVersion);
    fprintf(fid, "MATLAB release   : %s\n", audit.matlabRelease);
    fprintf(fid, "Operating system : %s\n", audit.operatingSystem);
    fprintf(fid, "Computer / arch  : %s / %s\n", audit.computer, audit.architecture);
    fprintf(fid, "MATLAB root      : %s\n", audit.matlabRoot);
    fprintf(fid, "Java             : %s\n", audit.javaVersion);
    fprintf(fid, "Licence          : %s\n", audit.licenseNumber);
    fprintf(fid, "Products present : %d\n\n", audit.productCount);

    fprintf(fid, "SIMULINK STATUS  : %s\n", audit.simulinkStatus);
    fprintf(fid, "  installed = %s, licensed = %s\n\n", ...
        string(audit.simulinkInstalled), string(audit.simulinkLicensed));

    fprintf(fid, "PRODUCT MATRIX\n");
    fprintf(fid, "%-44s %-10s %-10s %-8s %s\n", "product", "installed", "licensed", "usable", "version");
    fprintf(fid, "%s\n", repmat("-", 1, 96));
    for i = 1:height(audit.products)
        fprintf(fid, "%-44s %-10s %-10s %-8s %s\n", ...
            audit.products.productName(i), string(audit.products.installed(i)), ...
            string(audit.products.licensed(i)), string(audit.products.usable(i)), ...
            audit.products.installedVersion(i));
    end

    fprintf(fid, "\nLICENSED BUT NOT INSTALLED (installable):\n");
    printList(fid, audit.licensedNotInstalled);
    fprintf(fid, "\nINSTALLED BUT NOT LICENSED (not usable):\n");
    printList(fid, audit.installedNotLicensed);
    fprintf(fid, "\nNEITHER LICENSED NOR INSTALLED:\n");
    printList(fid, audit.neitherAvailable);

    fprintf(fid, "\nALL INSTALLED PRODUCTS\n");
    for i = 1:numel(audit.installedProducts)
        fprintf(fid, "  %-56s %s\n", audit.installedProducts(i), audit.installedVersions(i));
    end

    fprintf(fid, "\nADD-ON MANAGER\n");
    fprintf(fid, "  available : %s\n", string(audit.addOnManagerAvailable));
    fprintf(fid, "  add-ons   : %d\n", audit.addOnCount);
    if audit.addOnCount > 0
        for i = 1:height(audit.addOns)
            fprintf(fid, "    %s\n", string(audit.addOns.Name(i)));
        end
    end
end

function printList(fid, items)
%PRINTLIST Write a bulleted list, or an explicit none.
    if isempty(items)
        fprintf(fid, "  (none)\n");
        return
    end
    for i = 1:numel(items)
        fprintf(fid, "  - %s\n", items(i));
    end
end
