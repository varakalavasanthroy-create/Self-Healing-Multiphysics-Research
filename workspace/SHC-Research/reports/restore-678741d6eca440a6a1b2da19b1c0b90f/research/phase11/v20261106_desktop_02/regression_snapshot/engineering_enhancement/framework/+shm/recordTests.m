function report=recordTests(results,label,outputDirectory)
%RECORDTESTS Preserve an actual matlab.unittest result array, including failures.
% No self-approval or scientific validation is inferred from a software pass.
    assert(isa(results,'matlab.unittest.TestResult'),'shm:TestRecord','Actual TestResult array required.');
    if ~isfolder(outputDirectory), mkdir(outputDirectory); end
    token=char(java.util.UUID.randomUUID());
    stem=fullfile(outputDirectory,char(string(label)+"_"+string(token)));
    names=string({results.Name})'; passed=[results.Passed]'; failed=[results.Failed]';
    incomplete=[results.Incomplete]'; duration=[results.Duration]';
    details=table(names,passed,failed,incomplete,duration);
    writetable(details,[stem,'.csv']);
    report=struct('label',string(label),'matlabVersion',string(version), ...
        'executedAtUTC',string(datetime('now','TimeZone','UTC','Format',"yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'total',numel(results),'passed',sum(passed),'failed',sum(failed), ...
        'incomplete',sum(incomplete),'status',"PASSED",'scientificValidation',"NOT_EXECUTED", ...
        'criteria',table2struct(details),'csvPath',string([stem,'.csv']));
    if any(failed|incomplete), report.status="FAILED"; end
    report.jsonPath=string([stem,'.json']);
    fid=fopen(report.jsonPath,'w'); assert(fid>=0,'shm:Output','Cannot write test record.');
    cleanup=onCleanup(@()fclose(fid)); fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
end
