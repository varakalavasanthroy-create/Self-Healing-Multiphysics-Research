function tests=testLiteratureSupplyBaseline
tests=functiontests(localfunctions);
end
function p=fixture()
p=struct('unit_system','SI_m_Pa_s_rad','D',180e-6,'t',1.8e-6,'vf',0.1, ...
    'h',1e-6,'w',1e-3,'L',1e-2,'x0',100e-6,'mu',0.004,'gamma',0.032, ...
    'theta',pi/6,'reservoir',2e-13,'time',[0,0.1,1,100]);
end
function testCorrectedGeometry(testCase)
p=fixture();r=literatureSupplyBaseline(p);
verifyEqual(testCase,r.cube_side,312.5638247e-6,'RelTol',1e-9);
verifyEqual(testCase,r.capsule_volume/r.cube_side^3,p.vf,'AbsTol',1e-14);
end
function testCoreAndShellConservation(testCase)
p=fixture();r=literatureSupplyBaseline(p);
verifyEqual(testCase,r.core_fraction,(1-2*p.t/p.D)^3,'AbsTol',1e-14);
verifyEqual(testCase,r.core_volume+r.shell_volume,r.capsule_volume,'RelTol',1e-14);
end
function testSupplyIsLengthNotEfficiency(testCase)
p=fixture();r=literatureSupplyBaseline(p);
verifyEqual(testCase,r.ideal_supply_per_area,p.vf*p.D*r.core_fraction,'RelTol',1e-14);
verifyGreaterThan(testCase,r.ideal_capacity_ratio,1); % supply may exceed capacity; never call it recovery
end
function testFiniteReservoir(testCase)
p=fixture();r=literatureSupplyBaseline(p);
verifyLessThanOrEqual(testCase,max(r.delivered_volume),p.reservoir*(1+1e-12));
verifyEqual(testCase,r.front(end),p.x0+p.reservoir/(p.w*p.h),'RelTol',1e-12);
verifyLessThan(testCase,max(abs(r.volume_balance_residual)),1e-26);
end
function testInitialConditionAndTimeScaling(testCase)
p=fixture();p.reservoir=1e-8;r=literatureSupplyBaseline(p);
verifyEqual(testCase,r.front(1),p.x0,'AbsTol',1e-15);
verifyEqual(testCase,r.front(2)^2-p.x0^2,r.front_square_rate*p.time(2),'RelTol',1e-12);
p.mu=2*p.mu;s=literatureSupplyBaseline(p);
verifyEqual(testCase,s.front_square_rate,r.front_square_rate/2,'RelTol',1e-14);
end
function testRejectInvalidThickness(testCase)
p=fixture();p.t=p.D/2;verifyError(testCase,@()literatureSupplyBaseline(p),'lit:Thickness');
end
function testRejectImpossibleCell(testCase)
p=fixture();p.vf=0.6;verifyError(testCase,@()literatureSupplyBaseline(p),'lit:Packing');
end
function testRejectWrongUnits(testCase)
p=fixture();p.unit_system='mm_MPa';verifyError(testCase,@()literatureSupplyBaseline(p),'lit:Units');
end
function testRejectNonWettingFixture(testCase)
p=fixture();p.theta=pi;verifyError(testCase,@()literatureSupplyBaseline(p),'lit:Wetting');
end
function testRejectSingularInitialFront(testCase)
p=fixture();p.x0=p.h;verifyError(testCase,@()literatureSupplyBaseline(p),'lit:Slender');
end
