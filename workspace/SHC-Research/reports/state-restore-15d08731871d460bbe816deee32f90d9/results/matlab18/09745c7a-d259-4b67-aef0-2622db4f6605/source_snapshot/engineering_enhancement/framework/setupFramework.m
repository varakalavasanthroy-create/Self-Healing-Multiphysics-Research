function info=setupFramework()
%SETUPFRAMEWORK Add the separate enhancement and corrected source copy to path.
% Original source is never changed. Call explicitly before running examples.
    root=fileparts(mfilename('fullpath')); baseline=fullfile(fileparts(root),'corrected_model');
    assert(isfolder(baseline),'shm:Setup','Corrected source copy missing.');
    addpath(genpath(baseline)); addpath(root,fullfile(root,'examples'));
    resolved=which('ProjectConfig');
    assert(startsWith(resolved,baseline,'IgnoreCase',true),'shm:Path','ProjectConfig resolves outside corrected copy.');
    info=struct('framework',root,'correctedModel',baseline,'resolvedConfig',resolved, ...
        'originalModified',false,'calibrationStatus','NOT_ESTABLISHED');
end
