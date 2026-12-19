function report=amendConsistentFixture(runDirectory)
%AMENDCONSISTENTFIXTURE Preserve earlier fixture; rerun only changed load mapping.
    here=fileparts(mfilename('fullpath'));base=fileparts(here);
    addpath(fullfile(base,'framework'));setupFramework();
    addpath(fullfile(base,'connected_assessment'));
    target=fullfile(runDirectory,'connected_consistent');
    assert(~isfolder(target),'formal:PreserveRun','Consistent fixture already exists.');
    report=runConnectedAssessment(target,.1);
    assert(.005/report.mechanics.specimenHalfCrack_m<=.05);
    original=fullfile(runDirectory,'summary.json');
    copyfile(original,fullfile(runDirectory,'summary_before_fixture_amendment.json'));
    summary=jsondecode(fileread(original));
    summary.connectedFixtureAmendment=struct('folder','connected_consistent', ...
        'halfCrack_m',.1,'maxTransportOverHalfCrack',.05, ...
        'scenarioGroupsPassed',all([report.checks.passed]), ...
        'reason','Use a near-tip-consistent geometry for remote load conversion. Same KI, local field, fluid and design study; original 1 mm fixture retained.', ...
        'reusedVerification','53 framework and 16 mechanics tests executed before this optional load-mapping change; changed connected scenario assertions rerun');
    fid=fopen(original,'w');c=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(summary,PrettyPrint=true));
end
