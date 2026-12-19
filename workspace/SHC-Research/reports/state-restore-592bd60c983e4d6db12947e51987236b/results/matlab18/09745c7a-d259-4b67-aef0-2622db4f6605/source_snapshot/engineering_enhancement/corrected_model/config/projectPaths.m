function paths = projectPaths(options)
%PROJECTPATHS Add every project folder to the MATLAB path and return the layout.
%   PATHS = PROJECTPATHS() adds all source folders and creates the output
%   folders if they are missing. Call this once before running any phase.
    arguments
        options.Verbose (1,1) logical = false
    end
    % Resolved from this file rather than from PROJECTROOT, so the function
    % works before any project folder is on the MATLAB path.
    root = fileparts(fileparts(mfilename("fullpath")));
    sourceFolders = ["config", "utils", "phase0", "phase1", "phase2", "phase3", ...
        "phase4", "phase5", "phase6", "phase7", "phase8", "phase9", "phase10", ...
        "tests", "validation", "simulink", "ANSYS", "CFD", "experimental"];
    outputFolders = ["results", "figures", "animations", "docs", "logs", "data"];
    for folder = sourceFolders
        target = fullfile(root, folder);
        if isfolder(target)
            addpath(target);
        end
    end
    for folder = outputFolders
        target = fullfile(root, folder);
        if ~isfolder(target)
            mkdir(target);
        end
    end
    paths.root = string(root);
    for folder = [sourceFolders, outputFolders]
        paths.(folder) = string(fullfile(root, folder));
    end
    if options.Verbose
        fprintf("Project root: %s\n", root);
    end
end
