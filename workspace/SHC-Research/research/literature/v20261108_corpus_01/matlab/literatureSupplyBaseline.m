function r=literatureSupplyBaseline(p)
% SI-only ideal encounter/supply and constant-aperture capillary fixture.
% This is an ADDITIVE mathematical benchmark, not a target healing model.
% Spheres: D,t [m], vf [1]. Slit: h,w,L,x0 [m], mu [Pa s],
% gamma [N/m], theta [rad], reservoir [m^3], time [s].
% n*A*D is the stationary planar-intersection MEAN, neglecting edge effects.
% It is not a probability of shell rupture or an experimental release law.
arguments
    p (1,1) struct
end
required={'unit_system','D','t','vf','h','w','L','x0','mu','gamma','theta','reservoir','time'};
assert(all(isfield(p,required)),'lit:Missing','Missing required input.');
assert(isequal(p.unit_system,'SI_m_Pa_s_rad'),'lit:Units','Explicit SI contract required.');
for name={'D','t','vf','h','w','L','x0','mu','gamma','reservoir'}
    validateattributes(p.(name{1}),{'double'},{'scalar','real','finite','positive'});
end
validateattributes(p.theta,{'double'},{'scalar','real','finite'});
assert(p.theta>=0 && p.theta<pi/2,'lit:Wetting','Benchmark requires 0<=theta<pi/2.');
validateattributes(p.time,{'double'},{'vector','real','finite','nonnegative','nonempty'});
assert(2*p.t<p.D,'lit:Thickness','Require 0<2t<D.');
assert(p.vf<=pi/6,'lit:Packing','One complete sphere in cubic cell requires vf<=pi/6.');
assert(p.x0<p.L && p.h<=p.x0/100,'lit:Slender','Require x0<L and h/x0<=0.01 for this benchmark.');
R=p.D/2;Ri=R-p.t;
r.capsule_volume=4*pi*R^3/3;
r.core_volume=4*pi*Ri^3/3;
r.shell_volume=r.capsule_volume-r.core_volume;
r.core_fraction=(Ri/R)^3;
r.cube_side=(r.capsule_volume/p.vf)^(1/3);
r.number_density=p.vf/r.capsule_volume;
r.ideal_intersections_per_area=r.number_density*p.D;
r.ideal_supply_per_area=r.ideal_intersections_per_area*r.core_volume;
% Pressure from two parallel walls, no curvature across channel width.
% h dx/dt = h^3*(2 gamma cos(theta)/h)/(12 mu x).
r.front_square_rate=p.h*p.gamma*cos(p.theta)/(3*p.mu);
r.uncapped_front=sqrt(p.x0^2+r.front_square_rate*p.time);
r.supply_limited_front=p.x0+p.reservoir/(p.w*p.h);
r.front=min(r.uncapped_front,min(p.L,r.supply_limited_front));
r.delivered_volume=p.w*p.h*(r.front-p.x0);
r.remaining_reservoir=max(0,p.reservoir-r.delivered_volume);
r.volume_balance_residual=r.delivered_volume+r.remaining_reservoir-p.reservoir;
r.ideal_capacity_ratio=r.ideal_supply_per_area/p.h;
r.classification='SYNTHETIC_MATHEMATICAL_DEMONSTRATION';
r.physical_validation='NOT_ESTABLISHED';
r.scope='Ideal supply opportunity; no activation, rupture, wetting calibration, ROMP or mechanical recovery prediction.';
assert(all(isfinite(r.front)) && all(r.delivered_volume>=0),'lit:Stability','Nonfinite or negative transport.');
end
