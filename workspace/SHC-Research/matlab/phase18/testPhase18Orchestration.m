function tests=testPhase18Orchestration
    tests=functiontests(localfunctions);
end
function testGammaMomentsAndPositivity(t)
    N=50000;
    for shape=[.5,1,16]
        samples=shcGammaSamples(RandStream('threefry',Seed=73),shape,2,N);
        t.verifyTrue(all(samples>0));
        t.verifyEqual(mean(samples),2*shape,'AbsTol',12*sqrt(shape/N));
        t.verifyEqual(var(samples),4*shape,'RelTol',.12);
    end
end
function testGammaReproducibilityAndRNGIsolation(t)
    before=rng;
    a=shcGammaSamples(RandStream('threefry',Seed=42),2,3,50);
    b=shcGammaSamples(RandStream('threefry',Seed=42),2,3,50);
    t.verifyEqual(a,b);t.verifyEqual(rng,before);
end
function testEvidenceMissingAndSynthetic(t)
    out=shcEvidenceCategory(struct(),{'mu'},'OPEN',298.15);
    t.verifyEqual(out.category,'NOT_IDENTIFIABLE');
    r=struct('value',.008,'unit','Pa s','formulationId','OPEN', ...
        'temperatureRangeK',[293,303],'provenance','SYNTHETIC');
    out=shcEvidenceCategory(struct('mu',r),{'mu'},'OPEN',298.15);
    t.verifyEqual(out.category,'SYNTHETIC_DEMONSTRATION');
    t.verifyEqual(out.scientificValidation,'NOT_ESTABLISHED');
    t.verifyError(@()shcEvidenceCategory(struct('mu',r),{'mu'},'OTHER',298.15),'shc:EvidenceDomain');
    t.verifyError(@()shcEvidenceCategory(struct('mu',r),{'mu'},'OPEN',400),'shc:EvidenceDomain');
end
function testMeasuredEvidenceNeedsArtifact(t)
    r=struct('value',.008,'unit','Pa s','formulationId','OPEN', ...
        'temperatureRangeK',[293,303],'provenance','MEASURED');
    t.verifyError(@()shcEvidenceCategory(struct('mu',r),{'mu'},'OPEN',298.15),'shc:Evidence');
end
function testHeldoutMetricsAndLeakage(t)
    rows=table(["validation";"validation"],["held_out";"held_out"], ...
        ["J/m2";"J/m2"],[0;2],[1;4], ...
        VariableNames={'batch_id','role','unit','observed','predicted'});
    out=shcHeldOutMetrics(rows,"fit","J/m2");
    t.verifyEqual(out.RMSE,sqrt(2.5),'AbsTol',1e-14);t.verifyEqual(out.MAE,1.5);
    t.verifyEqual(out.zeroObservedCount,1);t.verifyEqual(out.meanAbsoluteRelativeError,1);
    t.verifyError(@()shcHeldOutMetrics(rows,"validation","J/m2"),'shc:Leakage');
    t.verifyError(@()shcHeldOutMetrics(rows,"fit","Pa"),'shc:Units');
end
function testGridSelectionAndParetoContract(t)
    cfg=ProjectConfig();grid=shcConditionalGrid(cfg);rows=grid.candidates;
    eligible=rows.geometryEligible~=0;
    t.verifyEqual(rows.objective(grid.bestGridRow),min(rows.objective(eligible)));
    reconstructed=-rows.conditionalCoverage-.6*rows.assumedRuptureProbability ...
        +.8*max(rows.volumeFraction-.05,0)/.05;
    t.verifyEqual(rows.objective,reconstructed,'AbsTol',1e-14);
    t.verifyFalse(grid.manufacturingRecommendation);
    for i=1:height(grid.pareto)
        r=grid.pareto(i,:);
        dominates=eligible & rows.conditionalCoverage>=r.conditionalCoverage & ...
            rows.volumeFraction<=r.volumeFraction & ...
            (rows.conditionalCoverage>r.conditionalCoverage | rows.volumeFraction<r.volumeFraction);
        t.verifyFalse(any(dominates));
    end
end
