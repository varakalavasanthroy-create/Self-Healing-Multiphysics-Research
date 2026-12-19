function tests = testEnhancements
    tests=functiontests(localfunctions);
end
function p=base()
    p=struct('shape','constant','x0',2e-4,'xEnd',2e-3,'width',4e-5, ...
        'aperture',5e-6,'availableVolume',2e-14,'mu0',.008,'gamma',.032, ...
        'thetaDeg',25,'inletResistanceGeometry',1e17,'supplyPressureGauge',0, ...
        'temperatureK',298.15,'timeEnd',1);
    p.kinetics=struct('A1',0,'A2',0,'E1',0,'E2',0,'m',1,'n',1, ...
        'alpha0',0,'alphaGel',.7,'viscosityExponent',0);
end
function testConstantSlotTime(t)
    p=base(); out=simulateCapillaryCure(p);
    ell=p.availableVolume/(p.width*p.aperture);
    dp=2*p.gamma*cosd(p.thetaDeg)/p.aperture;
    expected=p.mu0*(p.width*p.aperture*p.inletResistanceGeometry*ell+6*ell^2/p.aperture^2)/dp;
    verifyEqual(t,out.time(end),expected,'RelTol',2e-5);
    verifyEqual(t,out.stopReason,'RESERVOIR_EXHAUSTED');
    verifyEqual(t,out.front(end),p.x0+ell,'RelTol',1e-8);
end
function testTaperedSlotTime(t)
    p=base(); p.shape='taper'; p.apertureScale=26e-6/sqrt(5e-3);
    out=simulateCapillaryCure(p); L=out.front(end); k=p.apertureScale;
    A=p.gamma*cosd(p.thetaDeg)*k/(12*p.mu0);
    original=(p.x0^(-.5)*(L^2-p.x0^2)/2-(2/3)*(L^1.5-p.x0^1.5))/A;
    inlet=p.mu0*p.width*k^2*p.inletResistanceGeometry*(L^2-p.x0^2)/(4*p.gamma*cosd(p.thetaDeg));
    verifyEqual(t,out.time(end),original+inlet,'RelTol',3e-5);
end
function testFiniteReservoirAndFlux(t)
    p=base(); out=simulateCapillaryCure(p);
    verifyGreaterThanOrEqual(t,min(out.remainingVolume),-p.availableVolume*1e-8);
    verifyLessThan(t,out.normalizedLedgerResidual,1e-12);
    % Separate approximate time quadrature, not just the algebraic ledger.
    verifyEqual(t,trapz(out.time,out.flowRate),out.filledVolume(end),'RelTol',.06);
end
function testBlockedNonWetting(t)
    p=base(); p.thetaDeg=110; out=simulateCapillaryCure(p);
    verifyEqual(t,out.filledVolume(end),0); verifyEqual(t,out.stopReason,'PRESSURE_BLOCKED');
end
function testForcedNonWetting(t)
    p=base(); p.thetaDeg=110; p.supplyPressureGauge=1e5;
    out=simulateCapillaryCure(p); verifyGreaterThan(t,out.filledVolume(end),0);
end
function testGelTime(t)
    p=base(); p.kinetics.A1=100; p.kinetics.viscosityExponent=2;
    out=simulateCapillaryCure(p);
    verifyEqual(t,out.stopReason,'GELLED');
    verifyEqual(t,out.time(end),-log(1-p.kinetics.alphaGel)/100,'RelTol',2e-5);
    verifyLessThan(t,out.filledVolume(end),p.availableVolume);
end
function testWeibullUniformAndCompression(t)
    r=volumetricWeibull([10,10],[.5,.5],10,4,1);
    verifyEqual(t,r.probability,1-exp(-1),'AbsTol',1e-14);
    r=volumetricWeibull([-10,0],[.5,.5],10,4,1); verifyEqual(t,r.probability,0);
end
function testJointArealEstimator(t)
    r=populationArealDelivery([1,0,0,0],10,2,100);
    verifyEqual(t,r.volumePerArea,5); verifyEqual(t,r.fillingUpperBound,.05);
end
function testRejectGeometry(t)
    p=base(); p.inletResistanceGeometry=0;
    verifyError(t,@()simulateCapillaryCure(p),'Enhancement:Inputs');
end
function testCureContinuesAfterGel(t)
    p=base(); c=p.kinetics; c.A1=.1;
    out=cureHistory(c,298.15,100);
    verifyEqual(t,out.conversion(end),1-exp(-10),'AbsTol',2e-7);
    verifyGreaterThan(t,out.conversion(end),c.alphaGel);
end
function testEnergyVsStressIntensityEfficiency(t)
    p=struct('alphaBond',.2,'exponent',1,'bondedAreaFraction',.5, ...
        'mixingEfficiency',1,'residualGc',0,'localFullyCuredGc',100, ...
        'virginGc',100,'healedEprime',3e9,'virginEprime',3e9);
    out=healingEnergyClosure([0,1],p);
    verifyEqual(t,out.etaG,[0,.5],'AbsTol',1e-14);
    verifyEqual(t,out.etaK,[0,sqrt(.5)],'AbsTol',1e-14);
end
