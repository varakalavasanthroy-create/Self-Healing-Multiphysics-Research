function phi = checkVolumeFraction(phi)
%CHECKVOLUMEFRACTION Validate a capsule volume fraction against random close packing.
%   PHI = CHECKVOLUMEFRACTION(PHI) requires 0 <= PHI < 0.64, the random
%   close-packing limit for monodisperse spheres.
    arguments
        phi (1,1) double
    end
    guardRequire(phi >= 0 && phi < 0.64, ...
        sprintf("volume fraction %.4f outside [0, 0.64) random close packing", phi));
end
