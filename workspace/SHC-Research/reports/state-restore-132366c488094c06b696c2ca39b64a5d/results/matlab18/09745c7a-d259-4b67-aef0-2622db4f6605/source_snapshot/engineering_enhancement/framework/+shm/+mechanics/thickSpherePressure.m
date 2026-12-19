function field = thickSpherePressure(a,b,r,piPressure,poPressure,E,nu)
%THICKSPHEREPRESSURE Exact Lamé spherical shell under compressive pressures.
% a,b,r m; piPressure/poPressure Pa (positive compression), E Pa. No extra
% standalone -po is added to hoop stress. Small strain isotropic elasticity.
    arguments
        a (1,1) double {mustBeFinite,mustBePositive}
        b (1,1) double {mustBeFinite,mustBePositive}
        r double {mustBeFinite,mustBePositive}
        piPressure (1,1) double {mustBeFinite}
        poPressure (1,1) double {mustBeFinite}
        E (1,1) double {mustBeFinite,mustBePositive}
        nu (1,1) double {mustBeFinite}
    end
    assert(b>a && all(r(:)>=a) && all(r(:)<=b),'shm:Geometry','Require 0<a<=r<=b.');
    assert(nu>-1 && nu<.5,'shm:InvalidElasticity','Require -1<nu<0.5.');
    denom=(b-a)*(b^2+a*b+a^2);
    A=(piPressure*a^3-poPressure*b^3)/denom;
    B=(piPressure-poPressure)*a^3*b^3/denom;
    field.sigmaRR=A-B./r.^3;
    field.sigmaHoop=A+B./(2*r.^3);
    field.radialDisplacement=((1-2*nu)*A*r+(1+nu)*B./(2*r.^2))/E;
    field.A=A; field.B=B; field.radius=r;
    field.innerTraction=-piPressure; field.outerTraction=-poPressure;
    field.leadingMembrane=(piPressure-poPressure)*(a+b)/(4*(b-a));
    field.note="The differential-pressure membrane estimate omits the O(pressure) hydrostatic stress; use exact solution for total stress.";
end
