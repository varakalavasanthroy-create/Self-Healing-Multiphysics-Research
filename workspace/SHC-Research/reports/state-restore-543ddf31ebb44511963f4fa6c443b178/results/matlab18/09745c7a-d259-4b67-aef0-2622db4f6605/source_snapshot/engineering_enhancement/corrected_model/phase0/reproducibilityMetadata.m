function meta = reproducibilityMetadata(cfg)
%REPRODUCIBILITYMETADATA Capture everything needed to reproduce a run.
%   META = REPRODUCIBILITYMETADATA(CFG) records MATLAB version, installed
%   toolboxes, operating system, random seed, configuration identifier and
%   timestamp. Stored alongside every result set.
    arguments
        cfg (1,1) ProjectConfig
    end
    meta.matlabVersion = string(version());
    meta.matlabRelease = string(version("-release"));
    products = ver();
    meta.toolboxes = string({products.Name}');
    meta.toolboxVersions = string({products.Version}');
    meta.computer = string(computer());
    meta.seed = cfg.seed;
    meta.configId = cfg.configId;
    meta.configuration = cfg.toStruct();
    meta.sourceManifestFile = string(fullfile(projectRoot(), "SOURCE_PROVENANCE.json"));
    meta.codeRevision = "corrected-original-baseline-2026-10-30";
    meta.mcSamples = cfg.mcN;
    meta.mcLevels = cfg.mcLevels;
    meta.fullResolution = cfg.fullResolution;
    meta.timestamp = string(datetime("now", TimeZone="UTC", ...
        Format="uuuu-MM-dd'T'HH:mm:ss'Z'"));
    meta.hasSimulink = any(strcmpi(meta.toolboxes, "Simulink"));
    meta.hasStatistics = any(contains(meta.toolboxes, "Statistics"));
    meta.hasOptimization = any(strcmpi(meta.toolboxes, "Optimization Toolbox"));
    meta.hasGlobalOptimization = any(contains(meta.toolboxes, "Global Optimization"));
    meta.hasSymbolic = any(contains(meta.toolboxes, "Symbolic"));
    meta.projectRoot = string(projectRoot());
end
