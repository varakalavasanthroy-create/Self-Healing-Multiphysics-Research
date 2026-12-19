function tests=testPhase11Planning
    tests=functiontests(localfunctions);
end
function testInformationInverseAndNoSelectedCount(t)
    p=phase11PlanningStudy();inverse=inv(p.informationPerIndependentFailure);
    t.verifyEqual(inverse(2,2),6/pi^2,'AbsTol',1e-14);
    t.verifyEmpty(p.selectedCapsuleCount);
    t.verifyTrue(all(diff(p.table.shapeUpper95RelativeWidth)<0));
    t.verifyTrue(all(diff(p.table.twoGroup20pctScaleEffectApproxPower)>0));
end
function testReferenceVolumeEquivalence(t)
    observation=table("fixture", "right",2,Inf,1,{[1e6;2e6]},{[1e-15;3e-15]}, ...
        VariableNames={'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'});
    data=struct('observations',observation,'role','calibration','provenance','SYNTHETIC_TEST_ONLY');
    a=WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=1e-15,InitialScalePa=4e6,InitialShape=3,Fit=false);
    b=WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=8e-15,InitialScalePa=2e6,InitialShape=3,Fit=false);
    t.verifyEqual(a.logLikelihood,b.logLikelihood,'AbsTol',1e-12);
end
function testAllCensoredCannotFitTwoParameters(t)
    observations=table(["a";"b"],repmat("right",2,1),[1;2],[Inf;Inf],[1;1], ...
        repmat({1e6},2,1),repmat({1e-15},2,1), ...
        VariableNames={'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'});
    data=struct('observations',observations,'role','calibration','provenance','SYNTHETIC_TEST_ONLY');
    t.verifyError(@()WEIBULL_PARAMETER_ESTIMATION(data,ReferenceVolume_m3=1e-15, ...
        InitialScalePa=2e6,InitialShape=4),'phase11:Identifiability');
end
