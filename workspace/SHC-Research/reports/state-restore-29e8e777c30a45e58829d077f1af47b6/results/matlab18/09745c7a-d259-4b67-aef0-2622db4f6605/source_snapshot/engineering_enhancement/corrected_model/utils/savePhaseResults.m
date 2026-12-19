function savePhaseResults(phaseId, results, options)
%SAVEPHASERESULTS Persist a phase result set as MAT and any tables as CSV.
%   SAVEPHASERESULTS(PHASEID, RESULTS) writes results/<phaseid>_results.mat and
%   writes every table field of RESULTS to results/<phaseid>_<field>.csv.
    arguments
        phaseId (1,1) string
        results (1,1) struct
        options.ResultsDir (1,1) string = fullfile(projectRoot(), "results")
    end
    if ~isfolder(options.ResultsDir)
        mkdir(options.ResultsDir);
    end
    save(fullfile(options.ResultsDir, lower(phaseId) + "_results.mat"), "results", "-v7.3");
    fields = fieldnames(results);
    for i = 1:numel(fields)
        value = results.(fields{i});
        if istable(value)
            writetable(value, fullfile(options.ResultsDir, ...
                lower(phaseId) + "_" + fields{i} + ".csv"));
        end
    end
end
