function nu = checkPoisson(nu, name)
%CHECKPOISSON Validate a Poisson ratio against its thermodynamic bounds.
%   NU = CHECKPOISSON(NU, NAME) returns NU when -1 < NU < 0.5 and errors
%   otherwise. NU = 0.5 is rejected because (1 - 2*NU) appears in the Lame
%   parameter and would divide by zero.
    arguments
        nu double
        name (1,1) string = "nu"
    end
    guardRequire(all(isfinite(nu)), name + ": non-finite Poisson ratio");
    guardRequire(all(nu > -1.0), name + ": must be > -1 (thermodynamic bound)");
    guardRequire(all(nu < 0.5), name + ": must be < 0.5 (incompressible limit)");
end
