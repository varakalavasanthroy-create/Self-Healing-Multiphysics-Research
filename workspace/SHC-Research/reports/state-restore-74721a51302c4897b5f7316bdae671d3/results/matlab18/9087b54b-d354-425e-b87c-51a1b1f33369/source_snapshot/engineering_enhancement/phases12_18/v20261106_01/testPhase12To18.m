function tests=testPhase12To18
    tests=functiontests(localfunctions);
end
function setupOnce(t)
    here=fileparts(mfilename('fullpath'));base=fileparts(fileparts(here));
    before=path;t.addTeardown(@path,before);addpath(fullfile(base,'framework'));setupFramework();
    addpath(fullfile(base,'phase11_calibration','versions','v20261106_01'));addpath(here);
end
function ledger=ledgerFixture()
    ledger=struct('initial',10e-12,'retainedCore',2e-12,'inTransit',1e-12, ...
        'inCrackLiquid',3e-12,'inCrackPolymer',3e-12,'escaped',1e-12,'tolerance_kg',1e-20);
end
function testMassClosureAndConditionalFlow(t)
    [f,c]=syntheticInputs();o=DCPD_TRANSPORT_VALIDATION(f,c,ledgerFixture());
    t.verifyLessThanOrEqual(abs(o.measuredLedgerResidual_kg),1e-20);
    t.verifyLessThanOrEqual(o.model.filledVolume(end),f.availableVolume);
end
function testMassDoubleCountingRejected(t)
    [f,c]=syntheticInputs();l=ledgerFixture();l.inCrackPolymer=l.inCrackPolymer+l.inCrackLiquid;
    t.verifyError(@()DCPD_TRANSPORT_VALIDATION(f,c,l),'rd:MassClosure');
end
function d=rompFixture()
    time=(0:100:4000)';a=1-exp(-.001*time);b=(1-exp(-.0005*time)).^2;
    d=struct('time_s',time,'alpha',a,'network',b,'alphaStd',.01,'networkStd',.01, ...
        'temperature_K',298.15,'role','calibration','constantActivityAssumption',true,'provenance','SYNTHETIC_TEST_ONLY');
end
function testEffectiveKineticsRecovered(t)
    o=ROMP_PARAMETER_ESTIMATION(rompFixture());
    t.verifyEqual(o.propagationEffective_s_inv,.001,'RelTol',1e-5);
    t.verifyEqual(o.networkEffective_s_inv,.0005,'RelTol',1e-5);
    t.verifyGreaterThan(o.localSingularRatio,.01);
    t.verifyEqual(o.targetValidation,'NOT_ESTABLISHED');
end
function testKineticsSubcaseGuard(t)
    d=rompFixture();d.constantActivityAssumption=false;
    t.verifyError(@()ROMP_PARAMETER_ESTIMATION(d),'rd:Identifiability');
    d=rompFixture();d.role='held_out';t.verifyError(@()ROMP_PARAMETER_ESTIMATION(d),'rd:HeldOut');
end
function pairs=recoveryFixture()
    pairs=table(["a";"b";"c"],["I";"II";"III"],[100;200;300],[120;100;60],true(3,1),true(3,1), ...
        'VariableNames',{'pair_id','mode','virginGc_J_m2','healedGc_J_m2','matchedConditions','modePartitionReviewed'});
end
function testSeparateModeRatiosNotClipped(t)
    o=MODE_I_II_III_CALIBRATION(recoveryFixture());t.verifyEqual(o.etaG,[1.2;.5;.2],'AbsTol',1e-14);
end
function testModePurityGuard(t)
    d=recoveryFixture();d.modePartitionReviewed(3)=false;
    t.verifyError(@()MODE_I_II_III_CALIBRATION(d),'rd:RecoveryEvidence');
end
function testGaussianPropagationMatchesLinearMoments(t)
    rng(67);before=rng;o=propagateParameterUncertainty(@(x)x(1)+2*x(2),[0,0],[1,.4;.4,4],10000,41);
    t.verifyEqual(rng,before);t.verifyEqual(o.failureFraction,0);
    t.verifyEqual(o.mean,0,'AbsTol',.15);t.verifyEqual(o.variance,18.6,'AbsTol',1);
end
function testInvalidDrawsNotSilentlyDropped(t)
    o=propagateParameterUncertainty(@positiveOnly,0,1,1000,4);
    t.verifyGreaterThan(o.failureFraction,.3);t.verifyTrue(all(isnan(o.interval95)));
end
function y=positiveOnly(x)
    assert(x>0,'rd:NegativePhysicalInput','Fixture rejects nonpositive draw.');y=x;
end
function testInvalidCovarianceRejected(t)
    t.verifyError(@()propagateParameterUncertainty(@(x)sum(x),[0,0],diag([1,-1]),100,2),'rd:Covariance');
end
function d=weibullFixture()
    N=12;F=ones(N,1)*100;
    observations=table("same_"+string((1:N)'),repmat("exact",N,1),F,F,ones(N,1), ...
        repmat({1e6},N,1),repmat({1e-15},N,1),repmat("fit_batch",N,1), ...
        'VariableNames',{'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3','batch_id'});
    d=struct('observations',observations,'role','calibration','provenance','SYNTHETIC_TEST_ONLY');
end
function testWeibullBoundaryNotAccepted(t)
    t.verifyError(@()weibullEstimateReviewed(weibullFixture(),ReferenceVolume_m3=1e-15,InitialScalePa=100e6,InitialShape=4),'rd:BoundaryFit');
end
function testWeibullBatchLeakageRejected(t)
    t.verifyError(@()weibullEstimateReviewed(weibullFixture(),ReferenceVolume_m3=1e-15,InitialScalePa=100e6,InitialShape=4,HeldOutBatches="fit_batch"),'rd:Leakage');
end
