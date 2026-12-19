function out=slitFrontBenchmark(t,h,width,L,V,mu,gamma,theta,units)
%SLITFRONTBENCHMARK Exact viscous constant-slit front with finite supply cap.
% dx/dt=h^2*dp/(12*mu*x), dp=2*gamma*cos(theta)/h.
% x^2=h*gamma*cos(theta)*t/(3*mu). Volumes are incompressible m3.
% Uniform reservoir pressure, vented gas, zero neck/loss/gravity, no reaction;
% this is a verification solution, not actual post-rupture DCPD transport.
    arguments
        t (:,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        h (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        width (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        L (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        V (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        mu (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        gamma (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        theta (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        units (1,1) string
    end
    assert(units=="SI_rad",'eng:Units','Use SI with radians.');
    assert(theta<=pi,'eng:Angle','Contact angle must be in [0,pi].');
    assert(width/h>=20,'eng:SlitAspect','This benchmark neglects sidewalls; require width/h>=20.');
    c=max(cos(theta),0);unbounded=sqrt(h*gamma*c.*t/(3*mu));
    x=min(unbounded,min(V/(width*h),L));
    out=struct('front_m',x,'delivered_m3',width*h*x,'crackCapacity_m3',width*h*L, ...
        'fillingFraction',x/L,'unavailableSupply_m3',V-width*h*x,'capillaryPressure_Pa',2*gamma*cos(theta)/h, ...
        'classification','SYNTHETIC_MATHEMATICAL_BENCHMARK');
    assert(all(isfinite(x)) && all(out.delivered_m3<=V+64*eps(max(V,realmin))),'eng:Conservation','Supply exceeded.');
end
