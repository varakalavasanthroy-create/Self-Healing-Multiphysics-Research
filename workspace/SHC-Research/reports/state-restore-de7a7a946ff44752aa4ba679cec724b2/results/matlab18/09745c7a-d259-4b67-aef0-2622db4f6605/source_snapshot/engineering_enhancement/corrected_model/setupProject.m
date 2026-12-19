function paths = setupProject(options)
%SETUPPROJECT Put the project on the MATLAB path and report the environment.
%   SETUPPROJECT() adds every source folder, creates the output folders and
%   prints the MATLAB release together with the toolboxes the project needs.
%   Run this once after opening MATLAB, from anywhere.
%
%   Example
%     cd <project root>
%     setupProject
%     runAllTests
%     runAllPhases
    arguments
        options.Verbose (1,1) logical = true
    end
    here = fileparts(mfilename("fullpath"));
    addpath(fullfile(here, "config"));
    addpath(fullfile(here, "utils"));
    paths = projectPaths();
    if options.Verbose
        fprintf("Self-Healing Microcapsule digital twin, Phase 0 to Phase 10\n");
        fprintf("  project root : %s\n", paths.root);
        fprintf("  MATLAB       : %s\n", version("-release"));
        required = ["Symbolic Math Toolbox", "Statistics and Machine Learning Toolbox", ...
            "Optimization Toolbox", "Global Optimization Toolbox", "Simulink"];
        installed = string({ver().Name});
        for name = required
            if any(strcmpi(installed, name))
                fprintf("  [present ] %s\n", name);
            else
                fprintf("  [ABSENT  ] %s\n", name);
            end
        end
        fprintf("\nRun runAllTests to verify, then runAllPhases to execute P0 to P10.\n");
    end
end
