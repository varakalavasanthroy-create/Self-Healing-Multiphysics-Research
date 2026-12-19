% Trusted shm_agents benchmark driver. Execution output is outside the immutable bundle.
outputDir = getenv('SHM_TEST_OUTPUT');
nonce = getenv('SHM_RUN_NONCE');
assert(~isempty(outputDir) && ~isempty(nonce), 'shm:RunnerEnvironment', 'Missing runner environment');
report = struct();
report.nonce = nonce;
report.schema_version = 1;
report.environment = struct('matlab_version',version,'computer',computer);
report.checkcode = checkcode('crackPlaneStressField.m','-id');
report.checks = struct('name',{},'passed',{},'message',{});
report.checks(1).name = "independent_theta_zero_stress";
report.checks(1).passed = false;
report.checks(1).message = '';
try
    [field] = crackPlaneStressField(1, 0.001);
    expectedValue = 12.6156626101008;
    actualValue = field.p;
    assert(isnumeric(actualValue) && isreal(actualValue) && isequal(size(actualValue),size(expectedValue)) && all(isfinite(actualValue(:))) && all(abs(actualValue(:)-expectedValue(:)) <= 1e-12 + 1e-12*abs(expectedValue(:))), 'shm:BenchmarkMismatch', "field.p differs from independent expected value");
    report.checks(1).passed = true;
catch exception
    report.checks(1).message = [exception.identifier ': ' exception.message];
end
report.checks(2).name = "unchecked_geometry_must_not_claim_valid";
report.checks(2).passed = false;
report.checks(2).message = '';
try
    [field] = crackPlaneStressField(1, 0.001);
    assert(islogical(field.kDominant) && isequal(field.kDominant, false), 'shm:BenchmarkMismatch', "field.kDominant differs from independent expected value");
    report.checks(2).passed = true;
catch exception
    report.checks(2).message = [exception.identifier ': ' exception.message];
end
report.checks(3).name = "negative_capsule_radius_must_not_claim_valid";
report.checks(3).passed = false;
report.checks(3).message = '';
try
    [field] = crackPlaneStressField(1, 0.001, CapsuleOuterRadius=-0.0001);
    assert(islogical(field.kDominant) && isequal(field.kDominant, false), 'shm:BenchmarkMismatch', "field.kDominant differs from independent expected value");
    report.checks(3).passed = true;
catch exception
    report.checks(3).message = [exception.identifier ': ' exception.message];
end
report.checks(4).name = "zero_capsule_radius_must_not_claim_valid";
report.checks(4).passed = false;
report.checks(4).message = '';
try
    [field] = crackPlaneStressField(1, 0.001, CapsuleOuterRadius=0);
    assert(islogical(field.kDominant) && isequal(field.kDominant, false), 'shm:BenchmarkMismatch', "field.kDominant differs from independent expected value");
    report.checks(4).passed = true;
catch exception
    report.checks(4).message = [exception.identifier ': ' exception.message];
end
report.checks(5).name = "negative_crack_length_must_not_claim_valid";
report.checks(5).passed = false;
report.checks(5).message = '';
try
    [field] = crackPlaneStressField(1, 0.001, CharacteristicCrackLength=-0.01);
    assert(islogical(field.kDominant) && isequal(field.kDominant, false), 'shm:BenchmarkMismatch', "field.kDominant differs from independent expected value");
    report.checks(5).passed = true;
catch exception
    report.checks(5).message = [exception.identifier ': ' exception.message];
end
report.checks(6).name = "reject_negative_distance";
report.checks(6).passed = false;
report.checks(6).message = '';
try
    [field] = crackPlaneStressField(1, -0.001);
    error('shm:ExpectedErrorMissing','Expected guard error was not raised');
catch exception
    report.checks(6).passed = strcmp(exception.identifier, "MATLAB:validators:mustBePositive");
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
