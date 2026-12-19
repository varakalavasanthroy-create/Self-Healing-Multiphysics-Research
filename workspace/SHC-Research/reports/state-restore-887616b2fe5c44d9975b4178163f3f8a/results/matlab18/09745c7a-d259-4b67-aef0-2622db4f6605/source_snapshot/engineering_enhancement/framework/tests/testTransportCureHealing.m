function tests=testTransportCureHealing
    tests=functiontests(localfunctions);
end
function testPiecewiseLinearIntegral(t)
    g=shm.transport.profileGeometry([0;2],[1;3],4,16);
    verifyEqual(t,g.domainVolume,16,'AbsTol',1e-12);
    verifyEqual(t,g.front,2,'AbsTol',1e-12);
    verifyEqual(t,g.resistanceGeometry,(6/4)*(1-1/9),'AbsTol',1e-12);
end
function testConstantCapillaryTimeAndMass(t)
    [p,c]=syntheticInputs(); out=shm.transport.finiteReservoir(p,c);
    w=p.gap(1); ell=p.availableVolume/(p.width*w); pc=2*p.gamma*cosd(p.thetaDeg)/w;
    expected=c.muReference*(p.width*w*p.inletResistanceGeometry*ell+6*ell^2/w^2)/pc;
    verifyEqual(t,out.flowStopTime,expected,'RelTol',1e-4);
    verifyEqual(t,out.stopReason,'RESERVOIR_EXHAUSTED');
    verifyEqual(t,out.fillingFraction,p.availableVolume/out.domainVolume,'RelTol',1e-8);
    verifyLessThan(t,out.fluxRelativeError,.015);
    verifyGreaterThanOrEqual(t,min(out.remainingVolume),-1e-25);
end
function testTaperMeshRefinement(t)
    [p,c]=syntheticInputs(); k=26e-6/sqrt(.005);
    p.x=linspace(200e-6,2e-3,501)'; p.gap=k*sqrt(p.x);
    a=shm.transport.finiteReservoir(p,c); L=a.front(end); x0=p.x(1);
    A=p.gamma*cosd(p.thetaDeg)*k/(12*c.muReference);
    exact=(x0^(-.5)*(L^2-x0^2)/2-2*(L^1.5-x0^1.5)/3)/A ...
        +c.muReference*p.width*k^2*p.inletResistanceGeometry*(L^2-x0^2)/(4*p.gamma*cosd(p.thetaDeg));
    verifyEqual(t,a.flowStopTime,exact,'RelTol',2e-4);
end
function testIntactAndClosedShearNoFlow(t)
    [p,c]=syntheticInputs(); p.ruptured=false;
    a=shm.transport.finiteReservoir(p,c);
    verifyEqual(t,a.filledVolume(end),0); verifyEqual(t,a.stopReason,'INTACT_SHELL');
    verifyEqual(t,a.flowStopTime,0); verifyEqual(t,a.volumeAtFlowStop,0);
    p.ruptured=true; p.gap=zeros(size(p.gap));
    a=shm.transport.finiteReservoir(p,c);
    verifyEqual(t,a.stopReason,'NO_CONNECTED_OPEN_PATH'); verifyEqual(t,a.fillingFraction,0);
    g=shm.transport.aperture(zeros(3,1),0,0,true);
    verifyEqual(t,g.gap,zeros(3,1));
end
function testNeckAndNonwetting(t)
    verifyEqual(t,shm.transport.ruptureNeckResistance(1,0),Inf);
    verifyEqual(t,shm.transport.ruptureNeckResistance(2,1),16/pi,'RelTol',1e-14);
    [p,c]=syntheticInputs(); p.thetaDeg=110;
    a=shm.transport.finiteReservoir(p,c); verifyEqual(t,a.filledVolume(end),0);
    p.supplyPressureGauge=1e5;
    a=shm.transport.finiteReservoir(p,c); verifyGreaterThan(t,a.filledVolume(end),0);
end
function testTrappedGasSlowsFront(t)
    [p,c]=syntheticInputs(); p.availableVolume=2e-13; p.timeEnd=.005;
    a=shm.transport.finiteReservoir(p,c); p.gasModel='trapped';
    b=shm.transport.finiteReservoir(p,c);
    verifyLessThan(t,b.filledVolume(end),a.filledVolume(end));
end
function testROMPAnalyticalCatalystLoss(t)
    [~,c]=syntheticInputs(); c.Apropagation=.2; c.Adeactivation=.1;
    out=shm.cure.rompHistory(c,10);
    exact=1-exp(-.2*(1-exp(-1))/.1);
    verifyEqual(t,out.alpha(end),exact,'AbsTol',2e-7);
    verifyEqual(t,out.active(end),exp(-1),'AbsTol',2e-7);
end
function testNetworkAndPostGel(t)
    [~,c]=syntheticInputs(); c.Apropagation=1; c.Anetwork=1;
    out=shm.cure.rompHistory(c,10);
    verifyEqual(t,out.alpha(end),1-exp(-10),'AbsTol',2e-7);
    verifyEqual(t,out.network(end),1-11*exp(-10),'AbsTol',2e-7);
    verifyLessThan(t,out.gelTime,10); verifyEqual(t,out.viscosity(end),Inf);
    verifyGreaterThanOrEqual(t,min(out.alpha-out.network),-1e-8);
end
function testActivationDelayAndHeatBalance(t)
    [~,c]=syntheticInputs(); c.active0=0; c.precursor0=1;
    c.Aactivation=1; c.Apropagation=1; c.activationDelay=2;
    out=shm.cure.rompHistory(c,1); verifyEqual(t,out.alpha(end),0,'AbsTol',1e-12);
    c.activationDelay=0; c.thermal=true; c.heatROMP=15000;
    out=shm.cure.rompHistory(c,5);
    verifyEqual(t,out.temperature(end)-c.temperature0,c.heatROMP*out.alpha(end)/c.heatCapacity,'AbsTol',1e-6);
    verifyEqual(t,out.precursor(end)+out.active(end),1,'AbsTol',1e-8);
end
function testCureArrestsFlowButContinuesReaction(t)
    [p,c]=syntheticInputs(); c.Apropagation=1e4; c.Anetwork=1e4; c.viscosityExponent=2;
    a=shm.transport.finiteReservoir(p,c);
    verifyEqual(t,a.stopReason,'GELLED');
    verifyLessThan(t,a.filledVolume(end),p.availableVolume);
    verifyGreaterThan(t,a.chemistry.network(end),c.networkGel);
end
function testModeDependentAreaAndRecovery(t)
    [~,~,p]=syntheticInputs();
    area=shm.healing.bondedArea([true;true;false],[true;false;false],[1;2;3]);
    verifyEqual(t,area.bondedFraction,1/6,'AbsTol',1e-14);
    out=shm.healing.modeDependentRecovery([0;1],.5,1,p);
    verifyEqual(t,out.etaG(2,:),[.5,.375,1/3],'AbsTol',1e-14);
    verifyEqual(t,out.etaK,sqrt(out.etaG),'AbsTol',1e-14);
    verifyNotEqual(t,out.Gc(2,1),out.Gc(2,3));
end
function testCohesiveEnergyAndIrreversibility(t)
    p=struct('stiffness',[1e12,2e12,3e12],'strength',[1e6,2e6,3e6], ...
        'Gc',[10,20,30],'interactionExponent',1);
    for direction=eye(3)'
        u=direction'; initial=shm.healing.proportionalCohesive(0,u,p,0);
        separation=linspace(0,initial.finalSeparation,10001)';
        a=shm.healing.proportionalCohesive(separation,u,p,0);
        verifyEqual(t,trapz(separation,a.traction*u'),initial.criticalEnergy,'RelTol',2e-5);
        verifyGreaterThanOrEqual(t,min(diff(a.damage)),-1e-14);
        b=shm.healing.proportionalCohesive(initial.initialSeparation/2,u,p,initial.finalSeparation);
        verifyEqual(t,b.traction,zeros(1,3),'AbsTol',1e-12);
    end
end
function testInvalidInputs(t)
    [p,c]=syntheticInputs(); p.inletResistanceGeometry=0;
    verifyError(t,@()shm.transport.finiteReservoir(p,c),'shm:FlowInput');
    c.Apropagation=-1;
    verifyError(t,@()shm.cure.rompHistory(c,1),'shm:ROMPInput');
end
function testArrayContractsAndScalarGel(t)
    [~,c]=syntheticInputs();
    verifyEqual(t,shm.cure.viscosity(.8,[290;300],c),[Inf;Inf]);
    verifyError(t,@()shm.cure.viscosity([.1,.2],[290;300],c),'shm:ViscosityInput');
    verifyError(t,@()shm.transport.aperture([0,1],[0;1],0,true),'shm:ApertureInput');
end
function testOpenFormulationMetadata(t)
    [~,c]=syntheticInputs(); out=shm.cure.rompHistory(c,1);
    verifyEqual(t,out.formulation.status,'OPEN_TARGET_FORMULATION');
    verifyTrue(t,isnan(out.formulation.catalystLoadingValue));
    verifyTrue(t,isnan(out.formulation.endoMoleFraction));
    verifyEqual(t,out.calibrationStatus,'SYNTHETIC');
    c.formulation.endoMoleFraction=.7; c.formulation.exoMoleFraction=.5;
    verifyError(t,@()shm.cure.rompHistory(c,1),'shm:ROMPInput');
end
