function out=finiteSlit(t,h,w,L,mu,dp,Rneck,V0)
% SI: t[s], h,w,L[m], mu[Pa s], dp[Pa], Rneck[Pa s/m^3], V0[m^3].
% Vented finite supply, constant positive pressure, rigid broad slit, no gas
% resistance/inertia/gravity/curing. NOT exact capsule/meniscus dynamics.
arguments
 t double {mustBeReal,mustBeFinite,mustBeNonnegative}
 h (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
 w (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
 L (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
 mu (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
 dp (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
 Rneck (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
 V0 (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
end
% dt/dx = wh*(Rneck + 12*mu*x/(wh^3))/dp.
% Stable inversion of A*x^2+B*x=dp*t; positive Rneck regularizes x=0.
A=6*mu/h^2; B=w*h*Rneck;
x=2*dp*t./(B+sqrt(B^2+4*A*dp*t));
limit=min(L,V0/(w*h));x=min(x,limit);
out.front_m=x;out.filled_m3=w*h*x;out.remaining_m3=max(0,V0-out.filled_m3);
out.flow_m3_s=dp./(Rneck+12*mu*x/(w*h^3));
out.flow_m3_s(x>=limit)=0;
out.stopTime_s=Inf;
if dp>0,out.stopTime_s=(A*limit^2+B*limit)/dp;end
out.label='CONDITIONAL_RIGID_VENTED_SLIT_NOT_MECHANICAL_HEALING';
end
