function results = runPhase2(cfg)
%RUNPHASE2 Geometry.
%   RESULTS = RUNPHASE2(CFG) builds the capsule, crack, two-dimensional section
%   and three-dimensional representative volume geometry and exercises the
%   crack-capsule intersection classifier across the full encounter range.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P2  geometry");
    results.phase = "P2";
    results.configId = cfg.configId;

    results.capsule = capsuleGeometry(cfg.capsuleDiameter, cfg.shellThickness);
    results.crack = crackGeometry(cfg);
    results.section = geometry2D(cfg);
    results.rve = geometry3D(cfg);

    offsets = [0, 0.5, 1.0, 1.2]*results.capsule.outerRadius;
    labels = ["centred"; "partial"; "tangent"; "beyond"];
    intersects = false(numel(offsets), 1);
    chordOverR = zeros(numel(offsets), 1);
    classification = strings(numel(offsets), 1);
    exposedArea = zeros(numel(offsets), 1);
    for i = 1:numel(offsets)
        record = intersectionGeometry(results.capsule.outerRadius, offsets(i));
        intersects(i) = record.intersects;
        chordOverR(i) = record.chordRadius/results.capsule.outerRadius;
        classification(i) = record.classification;
        exposedArea(i) = record.exposedArea;
    end
    normalisedOffset = (offsets/results.capsule.outerRadius)';
    results.intersection = table(labels, normalisedOffset, intersects, chordOverR, ...
        exposedArea, classification, ...
        VariableNames=["case", "offsetOverR", "intersects", "chordOverR", "exposedArea", "classification"]);

    quantity = ["capsule diameter"; "outer radius"; "core radius"; "shell thickness"; ...
        "thickness ratio t/R"; "core volume"; "shell volume"; "core volume fraction"; ...
        "Weibull stressed volume"; "aperture at front start"; "aperture at mouth"; ...
        "local taper at front"; "global taper"; "open crack volume"; "RVE edge"; ...
        "capsules placed"; "capsule volume fraction"];
    value = [cfg.capsuleDiameter; results.capsule.outerRadius; results.capsule.innerRadius; ...
        results.capsule.thickness; results.capsule.thicknessRatio; results.capsule.coreVolume; ...
        results.capsule.shellVolume; results.capsule.coreFraction; results.capsule.weibullVolume; ...
        results.crack.w0; results.crack.wL; results.crack.localTaperAtFront; ...
        results.crack.globalTaper; results.crack.volume; results.rve.edgeLength; ...
        results.rve.placedCount; results.rve.volumeFraction];
    unit = ["m"; "m"; "m"; "m"; "-"; "m^3"; "m^3"; "-"; "m^3"; "m"; "m"; "-"; "-"; ...
        "m^3"; "m"; "-"; "-"];
    results.summary = table(quantity, value, unit);

    guardRequire(results.capsule.isThinShell, ...
        "runPhase2: shell is not thin (t/R >= 0.2); the thin-shell reporting is invalid");
    guardRequire(results.crack.parallelPlateValid, ...
        "runPhase2: local taper exceeds 0.1, parallel-plate curvature is inadmissible");

    results.status = "GREEN";
    results.statusNote = sprintf("Capsule, crack and RVE geometry constructed and " + ...
        "checked. t/R = %.4f (thin shell). Local taper at the front is %.4f, so the " + ...
        "parallel-plate curvature assumption holds; the global taper is %.4f, which " + ...
        "is why a uniform-aperture Lucas-Washburn description is rejected. RSA placed " + ...
        "%d of %d capsules at volume fraction %.4f.", results.capsule.thicknessRatio, ...
        results.crack.localTaperAtFront, results.crack.globalTaper, ...
        results.rve.placedCount, results.rve.targetCount, results.rve.volumeFraction);

    savePhaseResults("phase2", results);
    sections = struct("heading", {"Status", "Geometry summary", "Crack-capsule intersection cases"}, ...
        "body", {results.status + " - " + results.statusNote, results.summary, results.intersection});
    writeReport("PHASE2_REPORT.md", "Phase 2 - Geometry", sections);
    logMessage("PASS", "P2 complete: " + results.status);
end
