% Trusted shm_agents benchmark driver. Execution output is outside the immutable bundle.
outputDir = getenv('SHM_TEST_OUTPUT');
nonce = getenv('SHM_RUN_NONCE');
assert(~isempty(outputDir) && ~isempty(nonce), 'shm:RunnerEnvironment', 'Missing runner environment');
report = struct();
report.nonce = nonce;
report.schema_version = 1;
report.environment = struct('matlab_version',version,'computer',computer);
report.checkcode = checkcode('modeIStress.m','-id');
report.checks = struct('name',{},'passed',{},'message',{});
report.checks(1).name = "unit distance hand calculation";
report.checks(1).passed = false;
report.checks(1).message = '';
try
    [p] = modeIStress(1, 1);
    expectedValue = 0.3989422804014327;
    actualValue = p;
    assert(isnumeric(actualValue) && isreal(actualValue) && isequal(size(actualValue),size(expectedValue)) && all(isfinite(actualValue(:))) && all(abs(actualValue(:)-expectedValue(:)) <= 1e-12 + 1e-12*abs(expectedValue(:))), 'shm:BenchmarkMismatch', "p differs from independent expected value");
    report.checks(1).passed = true;
catch exception
    report.checks(1).message = [exception.identifier ': ' exception.message];
end
report.checks(2).name = "fourfold distance halves stress";
report.checks(2).passed = false;
report.checks(2).message = '';
try
    [p] = modeIStress(1, 4);
    expectedValue = 0.19947114020071635;
    actualValue = p;
    assert(isnumeric(actualValue) && isreal(actualValue) && isequal(size(actualValue),size(expectedValue)) && all(isfinite(actualValue(:))) && all(abs(actualValue(:)-expectedValue(:)) <= 1e-12 + 1e-12*abs(expectedValue(:))), 'shm:BenchmarkMismatch', "p differs from independent expected value");
    report.checks(2).passed = true;
catch exception
    report.checks(2).message = [exception.identifier ': ' exception.message];
end
report.checks(3).name = "distance vector";
report.checks(3).passed = false;
report.checks(3).message = '';
try
    [p] = modeIStress(1, [1 4]);
    expectedValue = [0.3989422804014327 0.19947114020071635];
    actualValue = p;
    assert(isnumeric(actualValue) && isreal(actualValue) && isequal(size(actualValue),size(expectedValue)) && all(isfinite(actualValue(:))) && all(abs(actualValue(:)-expectedValue(:)) <= 1e-12 + 1e-12*abs(expectedValue(:))), 'shm:BenchmarkMismatch', "p differs from independent expected value");
    report.checks(3).passed = true;
catch exception
    report.checks(3).message = [exception.identifier ': ' exception.message];
end
report.checks(4).name = "zero distance guard";
report.checks(4).passed = false;
report.checks(4).message = '';
try
    [p] = modeIStress(1, 0);
    error('shm:ExpectedErrorMissing','Expected guard error was not raised');
catch exception
    report.checks(4).passed = strcmp(exception.identifier, "shm:InvalidDistance");
    report.checks(4).message = [exception.identifier ': ' exception.message];
end
report.checks(5).name = "negative distance guard";
report.checks(5).passed = false;
report.checks(5).message = '';
try
    [p] = modeIStress(1, -1);
    error('shm:ExpectedErrorMissing','Expected guard error was not raised');
catch exception
    report.checks(5).passed = strcmp(exception.identifier, "shm:InvalidDistance");
    report.checks(5).message = [exception.identifier ': ' exception.message];
end
report.checks(6).name = "zero intensity guard";
report.checks(6).passed = false;
report.checks(6).message = '';
try
    [p] = modeIStress(0, 1);
    error('shm:ExpectedErrorMissing','Expected guard error was not raised');
catch exception
    report.checks(6).passed = strcmp(exception.identifier, "shm:InvalidStressIntensity");
    report.checks(6).message = [exception.identifier ': ' exception.message];
end
report.test_count = numel(report.checks);
report.all_passed = report.test_count > 0 && all([report.checks.passed]);
fileId = fopen(fullfile(outputDir,'runtime_result.json'),'w');
assert(fileId ~= -1,'shm:ResultWrite','Could not create runtime report');
fprintf(fileId,'%s',jsonencode(report));
fclose(fileId);
if ~report.all_passed
    error('shm:TestsFailed','Independent MATLAB checks failed');
end
