function report = runImportedVerification(projectRoot, outputDirectory, executeStudy, portable, enhancementOverride)
% Fresh desktop records; historical archive files are never overwritten.
    if nargin < 3, executeStudy = false; end
    if nargin < 4, portable = false; end
    enhancement = fullfile(projectRoot,'imports','analytical-9e20085dd0f6','engineering_enhancement');
    if portable, enhancement=fullfile(projectRoot,'models','analytical-v1','engineering_enhancement'); end
    if nargin>=5 && strlength(string(enhancementOverride))>0, enhancement=char(enhancementOverride); end
    framework = fullfile(enhancement,'framework');
    originalPath = path; cleanupPath = onCleanup(@()path(originalPath));
    addpath(framework); setupFramework();
    phase11 = fullfile(enhancement,'phase11_calibration','versions','v20261106_01');
    phase12 = fullfile(enhancement,'phases12_18','v20261106_01');
    addpath(phase11,phase12);
    assert(isfolder(outputDirectory),'shc:Output','Adapter must reserve output directory.');
    report = struct('status','RUNNING','matlabVersion',version, ...
        'toolboxes',{ver},'scientificValidation','NOT_ESTABLISHED', ...
        'scope','Desktop mathematical/software verification; synthetic calibration fixtures');
    report.portableEvaluatedKernels=portable;
    report.optionalExcludedTests={};
    persist();
    suites = {fullfile(framework,'tests'), ...
        fullfile(enhancement,'priority_validation','audit','testIndependentMechanics.m'), ...
        fullfile(phase11,'testPhase11Weibull.m'),fullfile(phase12,'testPhase12To18.m')};
    labels = {'framework','independent_mechanics','weibull_inference','phase12_18'};
    if portable
        suites{end+1}=fullfile(projectRoot,'matlab','tests','testPortableKernels.m');
        labels{end+1}='portable_kernel_checks';
    end
    try
        passed = true;
        for i=1:numel(suites)
            suite = testsuite(suites{i});
            if portable && i==1 && (exist('fmincon','file')~=2 || exist('gamultiobj','file')~=2)
                omit=contains(string({suite.Name}),'testDesignOptimization/');
                report.optionalExcludedTests=cellstr(string({suite(omit).Name}));
                suite=suite(~omit);
                report.exclusionReason='Optimization/Global Optimization functions unavailable; optimizer validation remains unexecuted';
            end
            results = run(suite);
            assert(~isempty(results),'shc:EmptyTests','No tests were discovered.');
            report.(labels{i}) = shm.recordTests(results,labels{i},outputDirectory);
            passed = passed && all([results.Passed]) && ~any([results.Failed] | [results.Incomplete]);
            persist();
        end
        assert(passed,'shc:VerificationGate','Failed/incomplete tests block the study.');
        cfg=ProjectConfig(); cfg.crackApertureMode="derived_plane_strain";
        report.configuration=cfg.toStruct();
        report.status='VERIFICATION_PASSED'; persist();
        if executeStudy
            report.study=shm.runStudy(outputDirectory);
            report.status='CONDITIONAL_STUDY_EXECUTED'; persist();
        end
    catch problem
        report.status='FAILED';
        report.error=struct('identifier',problem.identifier,'message',problem.message);
        persist(); rethrow(problem);
    end
    function persist()
        dest=fullfile(outputDirectory,'desktop_verification.json');
        temp=[dest,'.tmp']; fid=fopen(temp,'w');
        assert(fid>=0,'shc:Output','Cannot open report.');
        closeFile=onCleanup(@()fclose(fid));
        fprintf(fid,'%s',jsonencode(report,PrettyPrint=true)); clear closeFile;
        movefile(temp,dest,'f');
    end
end
