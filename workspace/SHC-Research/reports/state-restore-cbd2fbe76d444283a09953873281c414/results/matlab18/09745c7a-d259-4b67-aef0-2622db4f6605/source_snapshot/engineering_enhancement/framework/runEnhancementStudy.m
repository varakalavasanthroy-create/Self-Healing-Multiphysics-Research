function report=runEnhancementStudy(outputDirectory)
%RUNENHANCEMENTSTUDY Verify first, then execute the declared conditional study.
% User-authorized deterministic phase manager; does not invent approvals,
% material data, ANSYS results or experimental validation. Fresh runs preserve
% failed attempts and stop dependent study when an actual code check fails.
    info=setupFramework();
    if nargin<1
        outputDirectory=fullfile(info.framework,'results',['run_',char(java.util.UUID.randomUUID())]);
    end
    assert(~isfolder(outputDirectory),'shm:OutputExists','Use a new run directory to preserve attempts.');
    mkdir(outputDirectory);
    results=runtests(fullfile(info.framework,'tests'));
    verification=shm.recordTests(results,'framework',outputDirectory);
    report=struct('outputDirectory',string(outputDirectory),'verification',verification, ...
        'status','VERIFICATION_FAILED','scientificValidation','NOT_EXECUTED');
    writeReport();
    assert(all([results.Passed])&&~any([results.Failed]|[results.Incomplete]), ...
        'shm:VerificationGate','Verification failed; downstream study was not executed.');
    report.status='VERIFICATION_PASSED_STUDY_PENDING'; writeReport();
    try
        study=shm.runStudy(outputDirectory);
    catch problem
        report.status='CONDITIONAL_STUDY_FAILED';
        report.studyError=struct('identifier',problem.identifier,'message',problem.message);
        writeReport(); rethrow(problem);
    end
    report.study=study; report.status='CONDITIONAL_STUDY_EXECUTED';
    writeReport();
    function writeReport()
        fid=fopen(fullfile(outputDirectory,'run_report.json'),'w');
        assert(fid>=0,'shm:Output','Cannot write run report.');
        closer=onCleanup(@()fclose(fid)); fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
    end
end
