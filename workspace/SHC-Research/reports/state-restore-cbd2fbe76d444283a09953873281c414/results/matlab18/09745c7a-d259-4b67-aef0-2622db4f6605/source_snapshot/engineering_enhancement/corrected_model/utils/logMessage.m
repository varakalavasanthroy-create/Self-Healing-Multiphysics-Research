function logMessage(level, message, options)
%LOGMESSAGE Write a timestamped line to the console and to the project run log.
%   LOGMESSAGE(LEVEL, MESSAGE) prints and appends to logs/run_log.txt.
%   LEVEL is one of "INFO", "PASS", "FAIL", "WARN", "PHASE", "GATE".
    arguments
        level (1,1) string
        message (1,1) string
        options.LogDir (1,1) string = fullfile(projectRoot(), "logs")
        options.Quiet (1,1) logical = false
    end
    stamp = string(datetime("now", Format="uuuu-MM-dd HH:mm:ss"));
    line = sprintf("[%s] %-5s %s", stamp, level, message);
    if ~options.Quiet
        disp(line);
    end
    if ~isfolder(options.LogDir)
        mkdir(options.LogDir);
    end
    fid = fopen(fullfile(options.LogDir, "run_log.txt"), "a");
    if fid > 0
        cleanup = onCleanup(@() fclose(fid));
        fprintf(fid, "%s\n", line);
    end
end
