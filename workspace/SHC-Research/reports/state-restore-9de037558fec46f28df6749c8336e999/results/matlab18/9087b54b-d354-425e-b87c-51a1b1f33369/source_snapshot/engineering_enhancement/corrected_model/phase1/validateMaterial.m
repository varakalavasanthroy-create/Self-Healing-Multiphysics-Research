function report = validateMaterial(material)
%VALIDATEMATERIAL Check an elastic material record for internal consistency.
%   REPORT = VALIDATEMATERIAL(MATERIAL) verifies the elastic identities
%   E = 9*K*G/(3*K + G) and nu = (3*K - 2*G)/(2*(3*K + G)) and confirms that
%   the moduli are positive. A liquid core with G = 0 is handled separately
%   because those identities degenerate.
    arguments
        material (1,1) struct
    end
    report.name = material.name;
    if material.G == 0
        report.isLiquid = true;
        report.pass = material.K > 0;
        report.residualE = 0;
        report.residualNu = 0;
        report.note = "liquid core: G = 0, elastic identities do not apply";
        guardRequire(report.pass, "validateMaterial: liquid core needs K > 0");
        return
    end
    report.isLiquid = false;
    eFromKG = 9*material.K*material.G/(3*material.K + material.G);
    nuFromKG = (3*material.K - 2*material.G)/(2*(3*material.K + material.G));
    report.residualE = abs(eFromKG - material.E)/material.E;
    report.residualNu = abs(nuFromKG - material.nu);
    report.pass = report.residualE < 1e-12 && report.residualNu < 1e-12 && ...
        material.K > 0 && material.G > 0;
    report.note = sprintf("E residual %.3e, nu residual %.3e", ...
        report.residualE, report.residualNu);
    guardRequire(report.pass, "validateMaterial: elastic identities violated for " + material.name);
end
