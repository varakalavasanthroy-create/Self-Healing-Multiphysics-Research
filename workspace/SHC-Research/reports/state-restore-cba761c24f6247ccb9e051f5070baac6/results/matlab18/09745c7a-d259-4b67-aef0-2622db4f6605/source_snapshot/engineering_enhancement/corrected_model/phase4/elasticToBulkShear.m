function [K, G] = elasticToBulkShear(E, nu)
%ELASTICTOBULKSHEAR Convert Young modulus and Poisson ratio to K and G.
%   [K, G] = ELASTICTOBULKSHEAR(E, NU) returns the bulk modulus
%   K = E/(3*(1 - 2*NU)) and the shear modulus G = E/(2*(1 + NU)).
    arguments
        E (1,1) double {mustBePositive}
        nu (1,1) double
    end
    checkPoisson(nu, "nu");
    K = E/(3*(1 - 2*nu));
    G = E/(2*(1 + nu));
end
