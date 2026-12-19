function writeReport(fileName, titleText, sections, options)
%WRITEREPORT Write a Markdown report from a list of section structs.
%   WRITEREPORT(FILENAME, TITLETEXT, SECTIONS) writes docs/FILENAME. SECTIONS is
%   a struct array with fields heading (string) and body (string or table).
    arguments
        fileName (1,1) string
        titleText (1,1) string
        sections (1,:) struct
        options.DocsDir (1,1) string = fullfile(projectRoot(), "docs")
    end
    if ~isfolder(options.DocsDir)
        mkdir(options.DocsDir);
    end
    fid = fopen(fullfile(options.DocsDir, fileName), "w");
    guardRequire(fid > 0, "writeReport: cannot open " + fileName);
    cleanup = onCleanup(@() fclose(fid));
    fprintf(fid, "# %s\n\n", titleText);
    fprintf(fid, "Generated %s UTC by the Self-Healing Microcapsule digital twin.\n\n", ...
        string(datetime("now", TimeZone="UTC", Format="uuuu-MM-dd HH:mm:ss")));
    for i = 1:numel(sections)
        fprintf(fid, "## %s\n\n", sections(i).heading);
        body = sections(i).body;
        if istable(body)
            fprintf(fid, "%s\n", tableToMarkdown(body));
        else
            fprintf(fid, "%s\n\n", body);
        end
    end
end

function text = tableToMarkdown(t)
%TABLETOMARKDOWN Render a MATLAB table as a Markdown pipe table.
    names = string(t.Properties.VariableNames);
    lines = strings(height(t) + 2, 1);
    lines(1) = "| " + strjoin(names, " | ") + " |";
    lines(2) = "|" + strjoin(repmat("---", 1, numel(names)), "|") + "|";
    for r = 1:height(t)
        cells = strings(1, numel(names));
        for c = 1:numel(names)
            value = t{r, c};
            if iscell(value)
                value = value{1};
            end
            if isnumeric(value) && isscalar(value)
                if isnan(value)
                    cells(c) = "NOT AVAILABLE";
                else
                    cells(c) = sprintf("%.6g", value);
                end
            elseif isnumeric(value)
                cells(c) = "[" + strjoin(compose("%.4g", value(:)'), ", ") + "]";
            elseif islogical(value)
                cells(c) = string(value);
            else
                cells(c) = replace(string(value), "|", "\|");
            end
        end
        lines(r + 2) = "| " + strjoin(cells, " | ") + " |";
    end
    text = strjoin(lines, newline) + newline;
end
