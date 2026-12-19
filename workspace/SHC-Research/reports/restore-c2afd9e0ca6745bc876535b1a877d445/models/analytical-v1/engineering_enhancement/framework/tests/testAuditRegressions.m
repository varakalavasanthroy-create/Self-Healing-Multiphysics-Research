function tests=testAuditRegressions
%TESTAUDITREGRESSIONS Retain independently discovered finite-input regressions.
% The independent derivation/tests remain in priority_validation/audit.
    tests=functiontests(localfunctions);
end
function testEnergyScaledBeforeSquaring(t)
    r=shm.mechanics.mixedModeFractureCriterion([1,.5,.25]*1e160,1e200,.25);
    verifyEqual(t,r.G,1.25e120,'RelTol',3e-11);
    verifyEqual(t,r.energyFractions,[.75,.1875,.0625],'RelTol',3e-11);
    verifyEqual(t,r.Kenergy,sqrt(4/3)*1e160,'RelTol',3e-11);
end
function testInfiniteLogHazardSaturates(t)
    r=shm.damage.volumetricWeibull(10,1,1,1e308,1);
    verifyEqual(t,r.hazard,Inf);verifyEqual(t,r.probability,1);
    r=shm.damage.volumetricWeibull(.1,1,1,1e308,1);
    verifyEqual(t,r.hazard,0);verifyEqual(t,r.probability,0);
    r=shm.damage.volumetricWeibull([10,.1],[1,1],1,1e308,1);
    verifyEqual(t,r.hazard,Inf);verifyEqual(t,r.probability,1);
end
