function results = runPhase3(cfg)
%RUNPHASE3 Fracture and crack field.
%   RESULTS = RUNPHASE3(CFG) evaluates the Mode-I Williams field, verifies the
%   corrected plane-strain crack-plane decomposition, sweeps the angular and
%   radial dependence, compares plane strain with plane stress, and reports the
%   admissibility of the asymptotic field at the capsule standoff distance.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P3  fracture and crack field");
    results.phase = "P3";
    results.configId = cfg.configId;

    results.crackTip = crackTipStressState(cfg, Loading="crack tip");
    results.remote = crackTipStressState(cfg, Loading="remote");
    results.validity = finiteFieldValidity(cfg);

    nu = cfg.matrixNu;
    p = results.crackTip.p;
    ratio = struct("sigmaM", results.crackTip.sigmaM/p, ...
        "SXX", results.crackTip.SXX/p, "SYY", results.crackTip.SYY/p, ...
        "SZZ", results.crackTip.SZZ/p);
    results.crackPlaneRatios = ratio;
    expectedSZZ = (4*nu - 2)/3;
    guardRequire(abs(ratio.SZZ - expectedSZZ) < 1e-12, ...
        "runPhase3: crack-plane deviator SZZ/p does not match (4*nu - 2)/3");
    guardRequire(abs(ratio.SZZ - (-0.100)) > 1e-3, ...
        "runPhase3: obsolete SZZ = -0.100*p detected in the active field");

    theta = linspace(-pi, pi, 721);
    results.angularSweep = williamsCrackField(cfg.stressIntensity, ...
        cfg.crackTipDistance, theta, nu, Condition="plane strain", ...
        ShearModulus=cfg.matrixE/(2*(1 + nu)));
    radius = logspace(log10(cfg.capsuleDiameter/10), log10(20*cfg.capsuleDiameter), 300);
    results.radialSweep = williamsCrackField(cfg.stressIntensity, radius, 0, nu, ...
        Condition="plane strain");
    results.planeStress = williamsCrackField(cfg.stressIntensity, ...
        cfg.crackTipDistance, 0, nu, Condition="plane stress");

    quantity = ["p at capsule"; "sigmaM/p"; "SXX/p"; "SYY/p"; "SZZ/p"; ...
        "max principal"; "von Mises"; "triaxiality"; "plastic zone radius"; ...
        "d / plastic radius"; "field variation across D"];
    value = [p; ratio.sigmaM; ratio.SXX; ratio.SYY; ratio.SZZ; ...
        results.crackTip.maxPrincipal; results.crackTip.vonMises; ...
        results.crackTip.triaxiality; results.validity.plasticRadius; ...
        results.validity.plasticRatio; results.validity.fieldVariation];
    unit = ["Pa"; "-"; "-"; "-"; "-"; "Pa"; "Pa"; "-"; "m"; "-"; "-"];
    results.summary = table(quantity, value, unit);

    if results.validity.allSatisfied
        results.status = "GREEN";
    else
        results.status = "CONDITIONAL";
    end
    results.statusNote = sprintf("Mode-I Williams field implemented for plane strain " + ...
        "and plane stress. On the crack plane at nu = %.2f the corrected decomposition " + ...
        "gives sigmaM = %.3f*p and SXX = SYY = %+.3f*p, SZZ = %+.3f*p; the obsolete " + ...
        "SZZ = -0.100*p is absent. Far-field admissibility: %s", nu, ratio.sigmaM, ...
        ratio.SXX, ratio.SZZ, results.validity.verdict);

    savePhaseResults("phase3", results);
    condition = results.validity.conditions(:);
    satisfied = results.validity.satisfied(:);
    results.admissibility = table(condition, satisfied);
    sections = struct("heading", {"Status", "Crack-plane state at the capsule", ...
        "Asymptotic field admissibility", "Admissibility notes"}, ...
        "body", {results.status + " - " + results.statusNote, results.summary, ...
        results.admissibility, results.validity.verdict + " " + ...
        results.validity.kDominanceNote + " " + results.validity.yieldStressNote});
    writeReport("PHASE3_REPORT.md", "Phase 3 - Fracture and Crack Field", sections);
    logMessage("PASS", "P3 complete: " + results.status);
end
