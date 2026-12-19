function tests=testEngineeringUtilities
    tests=functiontests(localfunctions);
end
function testDimensionlessIdentities(t)
    x=flowRegimeAudit(970,.004,.032,.01,2e-6,969,9.81,"SI");
    verifyEqual(t,x.We,x.Re*x.Ca,'RelTol',1e-14);
    verifyEqual(t,x.Re,.00485,'RelTol',1e-14);
end
function testLedgerConserves(t)
    x=validateDeliveryBalance(10e-15,8e-15,6e-15,5e-15,1e-15,"m3_reference");
    verifyLessThan(t,x.relativeClosureError,1e-14);verifyTrue(t,isnan(x.mechanicalHealingEfficiency));
    verifyEqual(t,x.retainedUnreacted_m3,4e-15,'AbsTol',1e-29);
end
function testRejectsImpossibleDelivery(t)
    verifyError(t,@()validateDeliveryBalance(1e-15,1e-15,2e-15,0,0,"m3_reference"),'eng:MassBalance');
end
function testExplicitUnits(t)
    verifyError(t,@()flowRegimeAudit(970,.004,.032,.01,2e-6,969,9.81,"mm"),'eng:Units');
    verifyError(t,@()slitFrontBenchmark([0;1],2e-6,1e-3,.01,1e-14,.004,.032,.4,"deg"),'eng:Units');
end
function testExactFrontAndSupply(t)
    x=slitFrontBenchmark([0;1e-8;1],2e-6,1e-3,.01,1e-14,.004,.032,0,"SI_rad");
    verifyEqual(t,x.front_m(2)^2,2e-6*.032*1e-8/(3*.004),'RelTol',1e-14);
    verifyEqual(t,x.delivered_m3(3),1e-14,'RelTol',1e-14);verifyEqual(t,x.front_m(1),0);
end
function testNonwettingNoAdvance(t)
    x=slitFrontBenchmark([0;1],2e-6,1e-3,.01,1e-14,.004,.032,pi,"SI_rad");
    verifyEqual(t,x.front_m,[0;0]);verifyLessThan(t,x.capillaryPressure_Pa,0);
end
function testNearZeroSupply(t)
    x=slitFrontBenchmark([0;1],2e-6,1e-3,.01,0,.004,.032,0,"SI_rad");
    verifyEqual(t,x.delivered_m3,[0;0]);
end
