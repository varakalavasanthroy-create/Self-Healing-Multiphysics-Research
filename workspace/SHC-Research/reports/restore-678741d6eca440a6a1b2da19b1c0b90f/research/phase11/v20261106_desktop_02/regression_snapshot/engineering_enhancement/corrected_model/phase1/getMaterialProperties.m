function material = getMaterialProperties(name, cfg, options)
%GETMATERIALPROPERTIES Elastic properties of a named project material.
%   MATERIAL = GETMATERIALPROPERTIES(NAME, CFG) returns a struct with E, nu,
%   bulk modulus K, shear modulus G, Lame lambda, density, evidence tier and
%   source for NAME, one of "epoxy", "pmma" or "core".
%
%   Temperature dependence is applied only where evidence supports it. For the
%   epoxy matrix and the PMMA shell no measured E(T) exists for this system, so
%   requesting a temperature other than the reference raises an error rather
%   than extrapolating a modulus that was never measured.
    arguments
        name (1,1) string
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Temperature (1,1) double = cfg.temperature
    end
    referenceTemperature = 298.15;
    switch lower(name)
        case "epoxy"
            material.name = "epoxy matrix";
            material.E = cfg.matrixE;
            material.nu = cfg.matrixNu;
            material.rho = cfg.matrixRho;
            material.KIc = cfg.matrixKIc;
            material.tier = "A";
            material.source = "Brown 2004 Table I (E, K_Ic); nu adopted (tier E)";
        case "pmma"
            material.name = "PMMA shell";
            material.E = cfg.shellE;
            material.nu = cfg.shellNu;
            material.rho = 1180;
            material.KIc = NaN;
            material.tier = "B";
            material.source = "Peng 2020 EV-B01 nanoindentation; nu adopted (tier E)";
        case "core"
            material.name = "healing-agent core";
            material.E = NaN;
            material.nu = NaN;
            material.rho = cfg.coreRho;
            material.KIc = NaN;
            material.K = cfg.coreBulkModulus;
            material.G = 0;
            material.lambda = cfg.coreBulkModulus;
            material.tier = "D";
            material.source = "Organic liquid bulk modulus range; DCPD not measured";
            material.note = "Inviscid liquid core (A-02): carries hydrostatic pressure only, G = 0";
            material.temperature = options.Temperature;
            return
        otherwise
            error("SHM:unknownMaterial", "unknown material %s", name);
    end
    guardRequire(abs(options.Temperature - referenceTemperature) < 1e-9, ...
        sprintf("getMaterialProperties: E(T) for %s is NOT AVAILABLE. No measured " + ...
        "temperature dependence exists for this material system, so the modulus " + ...
        "cannot be evaluated at %.2f K. Use the reference temperature %.2f K and " + ...
        "report a sensitivity band.", name, options.Temperature, referenceTemperature));
    checkPoisson(material.nu, name + ".nu");
    material.K = material.E/(3*(1 - 2*material.nu));
    material.G = material.E/(2*(1 + material.nu));
    material.lambda = 2*material.G*material.nu/(1 - 2*material.nu);
    material.temperature = options.Temperature;
end
