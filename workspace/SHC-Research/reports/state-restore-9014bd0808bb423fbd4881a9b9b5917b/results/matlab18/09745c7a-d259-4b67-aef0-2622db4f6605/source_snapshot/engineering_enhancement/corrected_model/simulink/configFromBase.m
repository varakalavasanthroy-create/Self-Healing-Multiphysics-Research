function cfg = configFromBase()
%CONFIGFROMBASE Retrieve the project configuration used by the Simulink model.
%   The builder assigns SHMCONFIG in the base workspace before the model runs.
%   If it is absent the canonical configuration is returned, so these helpers
%   are also callable directly from a script or a test.
    if evalin("base", "exist('shmConfig', 'var')") == 1
        cfg = evalin("base", "shmConfig");
    else
        cfg = ProjectConfig();
    end
end
