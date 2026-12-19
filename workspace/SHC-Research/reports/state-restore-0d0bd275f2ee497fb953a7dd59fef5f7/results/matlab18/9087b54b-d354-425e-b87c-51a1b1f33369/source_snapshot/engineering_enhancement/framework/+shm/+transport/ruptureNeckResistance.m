function geometricResistance=ruptureNeckResistance(length_m,radius_m)
%RUPTURENECKRESISTANCE 8*l/(pi*r^4), m^-3; multiply by mu for Pa*s/m^3.
% Developed circular viscous neck only. Short-hole entrance/inertial losses
% require another measured/resolved model. A zero radius means closed (Inf).
    validateattributes(length_m,{'double'},{'real','scalar','finite','positive'});
    validateattributes(radius_m,{'double'},{'real','scalar','finite','nonnegative'});
    if radius_m==0, geometricResistance=Inf;
    else, geometricResistance=8*length_m/(pi*radius_m^4); end
end
