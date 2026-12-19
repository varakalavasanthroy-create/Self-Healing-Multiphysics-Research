function out=flowRegimeAudit(rho,mu,gamma,U,h,deltaRho,g,units)
%FLOWREGIMEAUDIT Dimensionless screening using hydraulic aperture h (SI).
% rho,deltaRho kg/m3; mu Pa*s; gamma N/m; U m/s; h m; g m/s2.
% h is explicitly the selected characteristic length, not an implicit diameter.
    arguments
        rho (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        mu (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        gamma (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        U (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        h (1,1) double {mustBeReal,mustBeFinite,mustBePositive}
        deltaRho (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        g (1,1) double {mustBeReal,mustBeFinite,mustBeNonnegative}
        units (1,1) string
    end
    assert(units=="SI",'eng:Units','Explicit SI declaration required.');
    out=struct('Re',rho*U*h/mu,'Ca',mu*U/gamma,'We',rho*U^2*h/gamma, ...
        'Bo',deltaRho*g*h^2/gamma,'characteristicLength_m',h,'classification','CONDITIONAL_SCREENING');
    assert(all(isfinite([out.Re,out.Ca,out.We,out.Bo])),'eng:Overflow','Dimensionless number overflow.');
    out.limitations="No target regime established without observed U and material inputs. No molecular length or slip data supplied; continuum/no-slip must be assessed separately. These numbers do not validate VOF or ignore startup inertia.";
end
