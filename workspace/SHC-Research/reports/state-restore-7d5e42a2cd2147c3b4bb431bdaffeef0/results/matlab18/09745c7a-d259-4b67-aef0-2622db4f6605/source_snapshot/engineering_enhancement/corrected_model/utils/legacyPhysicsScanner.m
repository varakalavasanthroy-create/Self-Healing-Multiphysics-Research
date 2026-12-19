function report = legacyPhysicsScanner(options)
%LEGACYPHYSICSSCANNER Scan the source tree for superseded physics.
%   REPORT = LEGACYPHYSICSSCANNER() searches every source file for the patterns
%   that identify physics this project has corrected and retired.
%
%   Historical mention is allowed and expected: the record of what was wrong is
%   part of the audit trail. What is forbidden is ACTIVE USE in executable code.
%
%   A mention counts as DOCUMENTED, not active, when it appears in a comment or
%   inside a string literal. String literals matter as much as comments here,
%   because the registers, error messages and test descriptions that name the
%   retired physics are documentation that happens to live in executable files.
%   The scanner therefore strips comments and string literals from each line and
%   only then looks for the pattern, so it flags a retired VARIABLE OR VALUE in
%   use and not a sentence about one. The scanner's own source is excluded, since
%   it necessarily contains every pattern it searches for.
%
%   Retired items
%     chi, G_eff, sigma_interp   the interpolation scheme replaced by the exact
%                                three-region solution
%     67.90 MPa, 80.65 MPa       shell stresses from the retired Lame-on-a-
%                                legacy-number route
%     w(L)^2                     lumped transport resistance, replaced by the
%                                distributed integral of dx/w^3
%     gelation-limited           the retired regime identification
%     1.35D                      a fill length from the retired transport model
%     Szz = -0.100p              the obsolete crack-plane deviator
    arguments
        options.Root (1,1) string = string(projectRoot())
        options.Folders (1,:) string = ["config", "utils", "phase0", "phase1", ...
            "phase2", "phase3", "phase4", "phase5", "phase6", "phase7", "phase8", ...
            "phase9", "phase10", "tests", "validation", "simulink", "ANSYS", "CFD", ...
            "experimental"]
    end
    patterns = ["\<chi\>", "G_eff", "sigma_interp", "sigma_cavity", "effective_modulus", ...
        "67\.90", "80\.65", "w\(L\)\^2", "gelation-limited", "1\.35D", "Szz = -0\.100"];
    description = ["chi interpolation variable"; "effective shear modulus G_eff"; ...
        "interpolated stress sigma_interp"; "cavity stress sigma_cavity"; ...
        "effective modulus blending"; "retired shell stress 67.90 MPa"; ...
        "retired shell stress 80.65 MPa"; "lumped transport resistance w(L)^2"; ...
        "retired gelation-limited regime"; "retired fill length 1.35D"; ...
        "obsolete crack-plane deviator Szz = -0.100p"];

    thisFile = string(mfilename("fullpath")) + ".m";
    files = strings(0, 1);
    for folder = options.Folders
        target = fullfile(options.Root, folder);
        if isfolder(target)
            found = dir(fullfile(target, "*.m"));
            files = [files; string(fullfile({found.folder}', {found.name}'))]; %#ok<AGROW>
        end
    end
    rootFiles = dir(fullfile(options.Root, "*.m"));
    files = [files; string(fullfile({rootFiles.folder}', {rootFiles.name}'))];
    files = files(~strcmpi(files, thisFile));

    pattern = patterns(:);
    activeHits = zeros(numel(patterns), 1);
    commentHits = zeros(numel(patterns), 1);
    activeFiles = strings(numel(patterns), 1);
    for p = 1:numel(patterns)
        activeList = strings(0, 1);
        for f = 1:numel(files)
            lines = readlines(files(f));
            for i = 1:numel(lines)
                line = lines(i);
                if isempty(regexp(line, patterns(p), "once"))
                    continue
                end
                executable = stripCommentsAndLiterals(line);
                if isempty(regexp(executable, patterns(p), "once"))
                    commentHits(p) = commentHits(p) + 1;
                else
                    activeHits(p) = activeHits(p) + 1;
                    activeList(end + 1, 1) = files(f); %#ok<AGROW>
                end
            end
        end
        if isempty(activeList)
            activeFiles(p) = "";
        else
            activeFiles(p) = strjoin(unique(activeList), "; ");
        end
    end

    active = activeHits > 0;
    report.table = table(pattern, description, activeHits, commentHits, active, activeFiles, ...
        VariableNames=["pattern", "description", "activeUses", "documentedMentions", ...
        "activeUseFound", "files"]);
    report.filesScanned = numel(files);
    report.totalActiveUses = sum(activeHits);
    report.pass = report.totalActiveUses == 0;
    if report.pass
        report.verdict = sprintf("CLEAN - %d files scanned, no retired physics in active code; " + ...
            "%d documented mentions retained as audit trail", report.filesScanned, sum(commentHits));
    else
        report.verdict = sprintf("FAIL - %d active uses of retired physics found", report.totalActiveUses);
    end
end

function executable = stripCommentsAndLiterals(line)
%STRIPCOMMENTSANDLITERALS Reduce a source line to its executable content.
%   Double-quoted and single-quoted literals are blanked first, then anything
%   from the first surviving comment character onwards is removed. What remains
%   is the part of the line that actually executes, which is the only part where
%   a retired quantity would be in use.
    executable = regexprep(line, '"[^"]*"', '""');
    executable = regexprep(executable, "'[^']*'", "''");
    commentStart = regexp(executable, "[%!]", "once");
    if ~isempty(commentStart)
        executable = extractBefore(executable, commentStart);
    end
    if ismissing(executable)
        executable = "";
    end
end
