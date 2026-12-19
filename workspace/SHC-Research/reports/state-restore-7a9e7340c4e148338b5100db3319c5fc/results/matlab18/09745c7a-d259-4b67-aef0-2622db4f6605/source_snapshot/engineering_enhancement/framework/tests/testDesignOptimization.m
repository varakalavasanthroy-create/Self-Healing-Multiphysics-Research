function tests=testDesignOptimization
%TESTDESIGNOPTIMIZATION Numerical optimizer contract, not calibrated design.
    tests=functiontests(localfunctions);
end

function setupOnce(t)
    framework=fileparts(fileparts(mfilename('fullpath')));
    previous=path; t.addTeardown(@path,previous);
    addpath(genpath(fullfile(fileparts(framework),'corrected_model')));
    t.assumeTrue(license('test','Optimization_Toolbox')==1 && ...
        license('test','GADS_Toolbox')==1,'Optimization toolboxes unavailable: test incomplete.');
    cfg=ProjectConfig();
    t.TestData.cfg=cfg;
    t.TestData.result=designOptimization(cfg,DiameterRange=[20e-6,24e-6], ...
        ThicknessRange=[1e-6,1.6e-6],DensityRange=[1e11,2e11], ...
        GridPoints=3,ParetoPopulation=12,ParetoGenerations=2,Seed=42);
end

function testNormalizedMapAndPhysicalFeasibility(t)
    out=t.TestData.result; z=out.refinementRaw.normalizedDesign;
    expectedD=20e-6+z(1)*4e-6;
    expectedRatio=.006+z(2)*(.225-.006);
    expectedDensity=exp(log(1e11)+z(3)*log(2));
    expected=[expectedD,expectedRatio*expectedD,expectedDensity];
    t.verifyEqual(out.refinementRaw.physicalDesign,expected,'RelTol',1e-12);
    physical=[out.refined;out.paretoDesigns{:,:}];
    t.verifyGreaterThanOrEqual(physical(:,1),20e-6*(1-1e-8));
    t.verifyLessThanOrEqual(physical(:,1),24e-6*(1+1e-8));
    t.verifyGreaterThanOrEqual(physical(:,2),1e-6*(1-1e-8));
    t.verifyLessThanOrEqual(physical(:,2),1.6e-6*(1+1e-8));
    t.verifyGreaterThanOrEqual(physical(:,2)./physical(:,1),.006-1e-14);
    t.verifyLessThanOrEqual(physical(:,2)./physical(:,1),.225+1e-14);
    t.verifyGreaterThanOrEqual(physical(:,3),1e11*(1-1e-8));
    t.verifyLessThanOrEqual(physical(:,3),2e11*(1+1e-8));
    t.verifyLessThanOrEqual((pi/6)*physical(:,3).*physical(:,1).^3,.20*(1+1e-8));
    t.verifyEqual(sum(out.paretoRaw.feasible),out.paretoSize);
end

function testGridIncumbentAndObjectiveArePreserved(t)
    out=t.TestData.result; cfg=t.TestData.cfg;
    recomputed=zeros(height(out.gridSearch),1);
    for k=1:height(out.gridSearch)
        physical=out.gridSearch{k,1:3};
        recomputed(k)=designObjective(physical,cfg);
    end
    t.verifyEqual(out.gridSearch.objective,recomputed,'AbsTol',1e-13);
    t.verifyEqual(out.gridBestValue,min(recomputed),'AbsTol',1e-13);
    t.verifyLessThanOrEqual(out.refinedValue,out.gridBestValue);
    t.verifyEqual(designObjective(out.refined,cfg),out.refinedValue,'AbsTol',1e-12);
    t.verifyTrue(out.refinementRaw.feasible || out.retainedGridIncumbent);
end
