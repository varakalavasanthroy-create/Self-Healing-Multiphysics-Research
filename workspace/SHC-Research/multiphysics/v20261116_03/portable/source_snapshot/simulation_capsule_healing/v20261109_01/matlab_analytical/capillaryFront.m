function x = capillaryFront(t,h,x0,L,mu,mug,gamma,theta)
% SI: t[s],h,x0,L[m],mu,mug[Pa s],gamma[N/m],theta[rad].
% Fully developed series liquid/gas resistance; negligible startup inertia.
arguments
 t double {mustBeFinite,mustBeNonnegative}
 h (1,1) double {mustBeFinite,mustBePositive}
 x0 (1,1) double {mustBeFinite,mustBePositive}
 L (1,1) double {mustBeFinite,mustBePositive}
 mu (1,1) double {mustBeFinite,mustBePositive}
 mug (1,1) double {mustBeFinite,mustBeNonnegative}
 gamma (1,1) double {mustBeFinite,mustBePositive}
 theta (1,1) double {mustBeFinite,mustBeNonnegative}
end
assert(x0<L && mug<=mu && theta<pi/2,'SHC:InvalidDomain','Invalid geometry, gas viscosity or contact angle');
a=(mu-mug)/2;b=(mu-mug)*x0+mug*L;c=h*gamma*cos(theta).*t/6;
x=x0+2*c./(b+sqrt(b^2+4*a*c));
assert(all(x<L,'all'),'SHC:ReachedOutlet','Benchmark front reached outlet');
end
