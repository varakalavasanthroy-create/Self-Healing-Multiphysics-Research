function tests=testCapillaryHealing
tests=functiontests(localfunctions);
end
function testWashburn(testCase)
t=[0,1e-6,1e-4];x=capillaryFront(t,1e-5,1e-4,4e-4,.004,0,.032,pi/3);
verifyEqual(testCase,x.^2,1e-8+1e-5*.032*cos(pi/3).*t/(3*.004),'RelTol',1e-13);
end
function testGasResistance(testCase)
t=[0,1e-6,1e-4];mu=.004;mg=1.7894e-5;x0=1e-4;L=4e-4;h=1e-5;gamma=.032;
x=capillaryFront(t,h,x0,L,mu,mg,gamma,pi/3);
rhs=6/(h*gamma*cos(pi/3))*((mu-mg)*(x.^2-x0^2)/2+mg*L*(x-x0));
verifyEqual(testCase,rhs,t,'AbsTol',1e-17);
end
function testEqualViscosity(testCase)
t=1e-4;x=capillaryFront(t,1e-5,1e-4,4e-4,.004,.004,.032,pi/3);
verifyEqual(testCase,x,1e-4+1e-5*.032*.5*t/(6*.004*4e-4),'RelTol',1e-13);
end
function testInvalidDomain(testCase)
verifyError(testCase,@()capillaryFront(0,1e-5,1e-3,4e-4,.004,0,.032,pi/3),'SHC:InvalidDomain');
end
function testGeometryAndUnits(testCase)
D=180e-6;t=1.8e-6;Vf=.1;L=D*(pi/(6*Vf))^(1/3);Ro=D/2;Ri=Ro-t;
verifyEqual(testCase,(4*pi*Ro^3/3)/L^3,Vf,'RelTol',1e-13);
verifyEqual(testCase,(4*pi*Ri^3/3)/(4*pi*Ro^3/3),(1-2*t/D)^3,'RelTol',1e-13);
verifyEqual(testCase,L*1e6,312.5638247,'AbsTol',1e-6);
verifyGreaterThan(testCase,Ri,0);verifyLessThan(testCase,Vf,pi/6);
end
