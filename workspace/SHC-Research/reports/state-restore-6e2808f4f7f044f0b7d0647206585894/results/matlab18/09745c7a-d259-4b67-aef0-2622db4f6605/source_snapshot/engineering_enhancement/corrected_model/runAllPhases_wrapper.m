% runAllPhases_wrapper.m - Wrapper for full pipeline execution with log capture
% This script captures the complete output of runAllPhases() to a log file
% and saves the final master struct.

fprintf('=== runAllPhases FULL EXECUTION ===\n');
fprintf('Timestamp: %s\n', datestr(now, 'yyyy-mm-dd HH:MM:SS'));
fprintf('MATLAB: %s\n', version);
fprintf('\n');

try
    tic;
    master = runAllPhases();
    elapsed = toc;
    
    fprintf('\n=== EXECUTION COMPLETE ===\n');
    fprintf('Status: %s\n', char(master.status));
    fprintf('Elapsed: %.1f s\n', elapsed);
    fprintf('Started: %s\n', char(master.startedAt));
    fprintf('Finished: %s\n', char(master.finishedAt));
    fprintf('\n');
    
    fprintf('=== PHASE STATUS BOARD ===\n');
    disp(master.phaseStatus);
    
    fprintf('\n=== FINAL GATE ===\n');
    fprintf('%s\n', char(master.final.overallNote));
    
    fprintf('\n=== TEST SUITE ===\n');
    fprintf('Passed: %d / %d\n', sum(master.tests.passed), height(master.tests));
    
    fprintf('\n=== FIGURES GENERATED ===\n');
    if isfield(master, 'figures')
        fprintf('Count: %d\n', height(master.figures));
    end
    
    fprintf('\n=== ANIMATIONS GENERATED ===\n');
    if isfield(master, 'animations')
        fprintf('Count: %d\n', height(master.animations));
    end
    
    % Save log to file
    fprintf('\n=== SAVING LOG ===\n');
    logPath = fullfile(projectRoot(), 'logs', 'runAllPhases_20260919.txt');
    fid = fopen(logPath, 'w');
    fprintf(fid, 'runAllPhases FULL EXECUTION LOG\n');
    fprintf(fid, 'Timestamp: %s\n', datestr(now));
    fprintf(fid, 'MATLAB: %s\n', version);
    fprintf(fid, 'Status: %s\n', char(master.status));
    fprintf(fid, 'Elapsed: %.1f s\n', elapsed);
    fprintf(fid, 'Tests: %d / %d passed\n', sum(master.tests.passed), height(master.tests));
    fprintf(fid, '\nPhase Status Board:\n');
    for i = 1:height(master.phaseStatus)
        fprintf(fid, '  %s  %s  %s\n', ...
            char(master.phaseStatus.phase(i)), ...
            char(master.phaseStatus.status(i)), ...
            char(master.phaseStatus.note(i)));
    end
    fprintf(fid, '\nFinal Gate: %s\n', char(master.final.overallNote));
    fclose(fid);
    fprintf('Log saved to: %s\n', logPath);
    
    fprintf('\n=== SUCCESS ===\n');
    
catch err
    elapsed = toc;
    fprintf('\n=== EXECUTION FAILED ===\n');
    fprintf('Error: %s\n', err.message);
    fprintf('Identifier: %s\n', err.identifier);
    fprintf('Elapsed at failure: %.1f s\n', elapsed);
    for i = 1:numel(err.stack)
        fprintf('  %s (line %d)\n', err.stack(i).name, err.stack(i).line);
    end
end
