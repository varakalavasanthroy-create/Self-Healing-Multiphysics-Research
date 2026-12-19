function results = toolboxSmokeTests(options)
%TOOLBOXSMOKETESTS Minimal independent exercise of each newly installed product.
%   RESULTS = TOOLBOXSMOKETESTS() builds and runs the smallest meaningful
%   artefact for Simulink, Simulink Test, Parallel Computing Toolbox and
%   Partial Differential Equation Toolbox, each with a known analytical answer,
%   and checks the answer.
%
%   These run BEFORE any project integration. A product that cannot integrate a
%   first-order ODE correctly is not going to be trusted with a coupled
%   multiphysics chain, and finding that out here costs seconds rather than
%   hours of misattributed debugging.
    arguments
        options.Cleanup (1,1) logical = true
        options.WorkDir (1,1) string = fullfile(projectRoot(), "results", "smoketests")
    end
    if ~isfolder(options.WorkDir)
        mkdir(options.WorkDir);
    end
    tests = {@simulinkSmokeTest, @simulinkTestSmokeTest, @parallelSmokeTest, @pdeSmokeTest};
    name = strings(numel(tests), 1);
    passed = false(numel(tests), 1);
    detail = strings(numel(tests), 1);
    elapsed = zeros(numel(tests), 1);
    for i = 1:numel(tests)
        timer = tic;
        try
            outcome = tests{i}(options);
            name(i) = outcome.name;
            passed(i) = outcome.passed;
            detail(i) = outcome.detail;
        catch err
            name(i) = string(func2str(tests{i}));
            passed(i) = false;
            detail(i) = "ERROR: " + string(err.message);
        end
        elapsed(i) = toc(timer);
        if passed(i)
            logMessage("PASS", sprintf("%-26s %s", name(i), detail(i)));
        else
            logMessage("FAIL", sprintf("%-26s %s", name(i), detail(i)));
        end
    end
    results = table(name, passed, detail, elapsed);
    % Persist the evidence BEFORE the guard fires. A guard that destroys the
    % diagnostic it was meant to protect is worse than no guard at all.
    writetable(results, fullfile(options.WorkDir, "toolbox_smoke_results.csv"));
    guardRequire(all(passed), "toolboxSmokeTests: a basic toolbox test failed - " + ...
        strjoin(name(~passed) + " (" + detail(~passed) + ")", "; "));
end

function out = simulinkSmokeTest(options)
%SIMULINKSMOKETEST Integrate dx/dt = -k*x and check against the exact solution.
%   The exact answer is x(t) = x0*exp(-k*t), so the solver is graded against
%   analysis rather than against itself.
    modelName = "shmSimulinkSmoke";
    k = 3.0;
    x0 = 2.0;
    stopTime = 1.0;
    if bdIsLoaded(char(modelName))
        close_system(char(modelName), 0);
    end
    new_system(char(modelName));
    cleanup = onCleanup(@() closeModel(modelName));

    add_block("simulink/Continuous/Integrator", modelName + "/Integrator", ...
        InitialCondition=num2str(x0), Position=[240, 100, 280, 140]);
    add_block("simulink/Math Operations/Gain", modelName + "/Gain", ...
        Gain=num2str(-k), Position=[160, 100, 200, 140]);
    add_block("simulink/Sinks/To Workspace", modelName + "/xout", ...
        VariableName="shmSmokeOut", SaveFormat="Structure With Time", ...
        Position=[340, 100, 400, 140]);
    add_line(modelName, "Gain/1", "Integrator/1");
    add_line(modelName, "Integrator/1", "xout/1");
    % Feedback: the integrator output drives the gain, closing dx/dt = -k*x.
    add_line(modelName, "Integrator/1", "Gain/1", autorouting="on");
    set_param(char(modelName), Solver="ode45", RelTol="1e-10", AbsTol="1e-12", ...
        StopTime=num2str(stopTime), SaveTime="on", SaveOutput="on");

    simulationOutput = sim(char(modelName));
    % SIM returns a Simulink.SimulationOutput; To Workspace variables live on
    % that object, not in the base workspace, whenever ReturnWorkspaceOutputs is
    % on (the default in recent releases). Reading the base workspace would
    % therefore fail even though the simulation succeeded.
    logged = readLoggedSignal(simulationOutput, "shmSmokeOut");
    finalValue = logged(end);
    exactValue = x0*exp(-k*stopTime);
    relativeError = abs(finalValue - exactValue)/abs(exactValue);

    out.name = "Simulink";
    out.passed = relativeError < 1e-6;
    out.detail = sprintf("dx/dt = -%.1fx integrated to %.8f, exact %.8f, relative error %.2e", ...
        k, finalValue, exactValue, relativeError);
end

function out = simulinkTestSmokeTest(options)
%SIMULINKTESTSMOKETEST Confirm the Simulink Test API is functional.
%   Creates a test file and a test case programmatically, which is the API the
%   project's Simulink test harness depends on.
    testFile = fullfile(options.WorkDir, "shmSmokeTestFile.mldatx");
    if isfile(testFile)
        delete(testFile);
    end
    file = sltest.testmanager.TestFile(char(testFile));
    cleanup = onCleanup(@() sltest.testmanager.clear());
    suite = getTestSuites(file);
    testCase = createTestCase(suite(1), "baseline", "smokeCase");
    hasCase = ~isempty(testCase) && strcmp(testCase.Name, "smokeCase");
    suiteCount = numel(getTestSuites(file));
    caseCount = numel(getTestCases(suite(1)));
    close(file);

    out.name = "Simulink Test";
    out.passed = hasCase && suiteCount >= 1 && caseCount >= 1;
    out.detail = sprintf("test file created with %d suite(s) and %d case(s) via the programmatic API", ...
        suiteCount, caseCount);
end

function out = parallelSmokeTest(~)
%PARALLELSMOKETEST Confirm parfor produces the same answer as for.
%   The sum of 1/i^2 to 4000 terms is compared between a serial loop and a
%   parallel one. Equality is required exactly, since parallelism must not
%   change arithmetic.
    n = 4000;
    serialTotal = 0;
    for i = 1:n
        serialTotal = serialTotal + 1/i^2;
    end
    workers = parallelWorkers(StartPool=true);
    parallelTerms = zeros(n, 1);
    parfor (i = 1:n, workers)
        parallelTerms(i) = 1/i^2;
    end
    parallelTotal = sum(parallelTerms);
    difference = abs(serialTotal - parallelTotal);

    out.name = "Parallel Computing";
    out.passed = workers > 0 && difference < 1e-12;
    out.detail = sprintf("%d workers; serial and parallel sums agree to %.2e", workers, difference);
end

function out = pdeSmokeTest(~)
%PDESMOKETEST Solve a Poisson problem with a known closed-form solution.
%   On the unit disc, -laplacian(u) = 1 with u = 0 on the boundary has the exact
%   solution u = (1 - r^2)/4, so the peak value is exactly 0.25. Grading against
%   that number confirms the toolbox is assembling and solving correctly rather
%   than merely running without error.
    model = createpde();
    geometryFromEdges(model, @circleg);
    applyBoundaryCondition(model, "dirichlet", Edge=1:model.Geometry.NumEdges, u=0);
    specifyCoefficients(model, m=0, d=0, c=1, a=0, f=1);
    generateMesh(model, Hmax=0.05);
    solution = solvepde(model);
    peakValue = max(solution.NodalSolution);
    exactPeak = 0.25;
    relativeError = abs(peakValue - exactPeak)/exactPeak;
    nodeCount = size(model.Mesh.Nodes, 2);

    out.name = "PDE Toolbox";
    out.passed = relativeError < 1e-3;
    out.detail = sprintf("Poisson on unit disc, %d nodes, peak %.6f vs exact 0.25, relative error %.2e", ...
        nodeCount, peakValue, relativeError);
end

function values = readLoggedSignal(simulationOutput, variableName)
%READLOGGEDSIGNAL Extract a To Workspace signal from a simulation result.
%   Handles the SimulationOutput object, a bare structure-with-time and a plain
%   numeric array, so the caller does not depend on which logging format the
%   model happened to be configured with.
    raw = [];
    if isa(simulationOutput, "Simulink.SimulationOutput")
        available = simulationOutput.who;
        if any(strcmp(available, variableName))
            raw = simulationOutput.get(char(variableName));
        end
    end
    if isempty(raw) && evalin("base", sprintf("exist('%s','var')", variableName)) == 1
        raw = evalin("base", char(variableName));
        evalin("base", sprintf("clear %s", variableName));
    end
    guardRequire(~isempty(raw), ...
        "readLoggedSignal: no logged variable named " + variableName + " in the simulation result");
    if isstruct(raw) && isfield(raw, "signals")
        values = raw.signals.values;
    elseif isa(raw, "timeseries")
        values = raw.Data;
    else
        values = raw;
    end
    values = values(:);
end

function closeModel(modelName)
%CLOSEMODEL Close a model without saving if it is still loaded.
    if bdIsLoaded(char(modelName))
        close_system(char(modelName), 0);
    end
end
