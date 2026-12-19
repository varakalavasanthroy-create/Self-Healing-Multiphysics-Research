function report = validateEvidenceTable(evidence)
%VALIDATEEVIDENCETABLE Enforce the tier discipline on the evidence table.
%   REPORT = VALIDATEEVIDENCETABLE(EVIDENCE) checks that every tier-F parameter
%   carries NaN rather than a number, that every tier-F parameter is marked
%   SENSITIVITY, and that no active parameter is missing a value. A tier-F
%   parameter that carries a number is the exact failure mode this project
%   exists to prevent: it would be read downstream as a constant.
    arguments
        evidence table
    end
    isUnknown = evidence.tier == "F";
    report.unknownCarryValue = evidence.name(isUnknown & ~isnan(evidence.value));
    report.unknownNotFlagged = evidence.name(isUnknown & evidence.status ~= "SENSITIVITY");
    report.activeMissingValue = evidence.name(~isUnknown & isnan(evidence.value));
    report.tierFCount = sum(isUnknown);
    report.totalCount = height(evidence);
    report.pass = isempty(report.unknownCarryValue) && ...
        isempty(report.unknownNotFlagged) && isempty(report.activeMissingValue);
    guardRequire(report.pass, ...
        "validateEvidenceTable: tier discipline violated - a tier-F parameter carries a value");
end
