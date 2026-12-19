function tests=testStage1
tests=functiontests(localfunctions);
end
function testFiniteLimit(t)
o=finiteSlit([0 1e6],2e-6,1e-4,1e-3,.004,16000,1e12,1e-14);
verifyEqual(t,o.filled_m3(end),1e-14,'RelTol',1e-13);
verifyEqual(t,o.remaining_m3+o.filled_m3,[1e-14 1e-14],'AbsTol',1e-28);
verifyEqual(t,o.flow_m3_s(end),0);
end
function testDifferentialFlux(t)
dt=1e-8;tm=1e-4;args={2e-6,1e-4,1e-3,.004,16000,1e12,1e-10};
o=finiteSlit([tm-dt tm tm+dt],args{:});
verifyEqual(t,(o.filled_m3(3)-o.filled_m3(1))/(2*dt),o.flow_m3_s(2),'RelTol',1e-7);
end
function testZeroPressure(t)
o=finiteSlit([0 1],2e-6,1e-4,1e-3,.004,0,1e12,1e-14);
verifyEqual(t,o.front_m,[0 0]);verifyEqual(t,o.flow_m3_s,[0 0]);
end
function testZeroSupply(t)
o=finiteSlit([0 1],2e-6,1e-4,1e-3,.004,1,1e12,0);
verifyEqual(t,o.flow_m3_s,[0 0]);
end
function testDomainLimit(t)
o=finiteSlit(1e6,2e-6,1e-4,1e-3,.004,16000,1e12,1e-10);
verifyEqual(t,o.front_m,1e-3);verifyEqual(t,o.filled_m3,2e-13,'RelTol',1e-13);
end
function testBranchContinuityEnergy(t)
o=slitNetwork([1 2;2 3;2 4],[1;1;1]*1e-3,[1;1;1]*1e-4,[1;1;1]*2e-6,.004,[1;3;4],[300;0;0]);
verifyEqual(t,o.pressure_Pa(2),100,'AbsTol',1e-12);
verifyEqual(t,o.flow_m3_s(1),sum(o.flow_m3_s(2:3)),'RelTol',1e-13);
verifyEqual(t,o.boundary_power_W,o.dissipation_W,'RelTol',1e-13);
end
function testSeriesAndParallel(t)
g=1e-4*(2e-6)^3/(12*.004*1e-3);
o=slitNetwork([1 2;2 3],[1;1]*1e-3,[1;1]*1e-4,[1;1]*2e-6,.004,[1;3],[100;0]);
verifyEqual(t,o.flow_m3_s,repmat(g*50,2,1),'RelTol',1e-13);
o=slitNetwork([1 2;1 2],[1;1]*1e-3,[1;1]*1e-4,[1;1]*2e-6,.004,[1;2],[100;0]);
verifyEqual(t,sum(o.flow_m3_s),2*g*100,'RelTol',1e-13);
end
function testUnanchored(t)
verifyError(t,@()slitNetwork([1 2;3 4],[1;1],[1;1],[1;1],1,[1;2],[1;0]),'SHC:Network');
end
