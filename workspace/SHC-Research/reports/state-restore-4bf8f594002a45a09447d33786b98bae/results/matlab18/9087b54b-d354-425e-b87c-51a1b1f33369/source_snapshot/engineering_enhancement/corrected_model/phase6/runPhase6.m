function results = runPhase6(cfg)
%RUNPHASE6 Release and finite-reservoir transport.
%   RESULTS = RUNPHASE6(CFG) runs the finite-reservoir tapered-crack transport
%   model, verifies mass conservation and grid convergence against the closed
%   form, audits the Young-Laplace assumptions, identifies the transport regime
%   from the dimensionless groups, sweeps the controlling parameters, and checks
%   the mandatory Phase 6 regression benchmarks.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    logMessage("PHASE", "P6  release and finite-reservoir transport");
    results.phase = "P6";
    results.configId = cfg.configId;

    transport = TransportModel(cfg);
    [time, position, ledger] = run(transport, Steps=cfg.transportSteps);
    results.transport = transport;
    results.time = time;
    results.position = position;
    results.ledger = ledger;
    results.aperture = transport.aperture(position);
    results.flowRate = transport.flowRate(position);
    results.capillaryPressure = transport.capillaryPressure(position);
    results.frontVelocity = [0; diff(position)./max(diff(time), eps)];

    guardRequire(ledger.conserved, ...
        sprintf("runPhase6: mass is not conserved, residual %.3e", ledger.residual));
    guardRequire(ledger.nonNegative, "runPhase6: remaining reservoir volume is negative");
    guardRequire(ledger.releasedVolume <= transport.coreVolume*(1 + 1e-12), ...
        "runPhase6: released volume exceeds the reservoir - fluid is being generated");
    guardRequire(ledger.stopReason == "RESERVOIR_EXHAUSTED", ...
        "runPhase6: the reservoir cutoff did not fire, so the extent is not reservoir-limited");

    % --- a non-binding reservoir must become time-limited instead -------------
    largeReservoir = TransportModel(cfg, CoreVolume=cfg.coreVolume*1e9);
    [~, ~, unboundedLedger] = run(largeReservoir, EndTime=1.0, Steps=cfg.transportSteps);
    results.unboundedLedger = unboundedLedger;
    guardRequire(unboundedLedger.stopReason ~= "RESERVOIR_EXHAUSTED", ...
        "runPhase6: a non-binding reservoir still reports reservoir exhaustion");

    % --- convergence ----------------------------------------------------------
    results.gridConvergence = transportGridConvergence(largeReservoir);
    guardRequire(results.gridConvergence.Properties.UserData.monotonic, ...
        "runPhase6: grid error against the closed form is not monotonically decreasing");
    guardRequire(results.gridConvergence.Properties.UserData.finestError < 1e-8, ...
        "runPhase6: finest grid does not match the closed form to 1e-8");
    results.quadratureConvergence = quadratureConvergence( ...
        @(t) (3*cos(t).^2 - 1)/2.*sin(t), 0, pi);

    % --- Young-Laplace gate at the front start and at the mouth ---------------
    crack = crackGeometry(cfg);
    gateFront = youngLaplaceGate(crack.w0, cfg, LocalTaper=crack.localTaperAtFront);
    gateMouth = youngLaplaceGate(crack.wL, cfg, LocalTaper=crack.localTaperAtMouth);
    location = ["at capsule"; "at mouth"];
    apertureValue = [crack.w0; crack.wL];
    bond = [gateFront.bond; gateMouth.bond];
    localTaper = [gateFront.localTaper; gateMouth.localTaper];
    pressure = [gateFront.pressure; gateMouth.pressure];
    verdict = [gateFront.verdict; gateMouth.verdict];
    results.youngLaplace = table(location, apertureValue, bond, localTaper, pressure, verdict);
    results.nonWettingGate = youngLaplaceGate(crack.w0, cfg, ContactAngleDeg=120);
    guardRequire(results.nonWettingGate.pressure <= 0, ...
        "runPhase6: a non-wetting fluid must not produce a positive driving pressure");
    results.contactAngleImbibition = contactAngleMode("imbibition");

    % --- regime ---------------------------------------------------------------
    results.groups = dimensionlessGroups(transport, ledger, cfg);

    % --- partial release ------------------------------------------------------
    apertureAtFront = crack.w0;
    fraction = releaseFraction(apertureAtFront, cfg.capsuleDiameter);
    partialTransport = TransportModel(cfg, CoreVolume=cfg.coreVolume*fraction);
    [~, ~, partialLedger] = run(partialTransport, Steps=cfg.transportSteps);
    results.releaseFraction = fraction;
    results.partialLedger = partialLedger;

    % --- sensitivity sweeps ---------------------------------------------------
    results.sensitivity = transportSensitivity(cfg);

    % --- mandatory regression benchmarks --------------------------------------
    benchmarks = regressionBenchmarks();
    quantity = ["fill length"; "fill length over D"; "partial release fill over D"; ...
        "Reynolds"; "Bond"; "capillary"; "Damkohler"];
    observed = [ledger.fillLength*1e6; ledger.fillLength/cfg.capsuleDiameter; ...
        partialLedger.fillLength/cfg.capsuleDiameter; results.groups.reynolds; ...
        results.groups.bond; results.groups.capillary; results.groups.damkohler];
    expected = [benchmarks.fillLengthMicron; benchmarks.fillLengthOverD; ...
        benchmarks.partialReleaseFillOverD; benchmarks.reynolds; benchmarks.bond; ...
        benchmarks.capillary; benchmarks.damkohler];
    unit = ["um"; "-"; "-"; "-"; "-"; "-"; "-"];
    tolerance = [benchmarks.relativeTolerance; benchmarks.relativeTolerance; ...
        benchmarks.relativeTolerance; repmat(benchmarks.groupTolerance, 4, 1)];
    relativeError = abs(observed - expected)./abs(expected);
    passed = relativeError < tolerance;
    results.regression = table(quantity, observed, expected, unit, relativeError, tolerance, passed);
    guardRequire(all(passed), ...
        "runPhase6: a mandatory transport regression benchmark changed - STOP and investigate");

    quantityName = ["released volume"; "remaining volume"; "mass residual"; ...
        "fill length"; "transport time"; "front speed"; "flow rate at front"; ...
        "capillary pressure at front"; "stop reason"];
    value = [ledger.releasedVolume; ledger.remainingVolume; ledger.residual; ...
        ledger.fillLength; ledger.finalTime; ledger.frontSpeed; ...
        results.flowRate(end); results.capillaryPressure(end); NaN];
    unitName = ["m^3"; "m^3"; "m^3"; "m"; "s"; "m/s"; "m^3/s"; "Pa"; ledger.stopReason];
    results.summary = table(quantityName, value, unitName, ...
        VariableNames=["quantity", "value", "unit"]);

    results.status = "CONDITIONAL";
    results.statusNote = sprintf("Transport model verified: mass conserved to %.1e, grid " + ...
        "convergence against the closed form reaches %.1e, quadrature order %.3f. The " + ...
        "reservoir cutoff fires and a non-binding reservoir becomes time-limited instead, " + ...
        "confirming that the EXTENT is reservoir-limited while the RATE is capillary-driven " + ...
        "and viscous-resisted (Da = %.2e). The result is CONDITIONAL because viscosity " + ...
        "(DG-14), surface tension (DG-12) and contact angle (DG-13) are all unmeasured, so " + ...
        "these numbers are a working point inside a sensitivity band, not a prediction.", ...
        abs(ledger.residual), results.gridConvergence.Properties.UserData.finestError, ...
        results.quadratureConvergence.Properties.UserData.meanOrder, results.groups.damkohler);

    savePhaseResults("phase6", results);
    sections = struct("heading", {"Status", "Mandatory regression benchmarks", ...
        "Grid convergence against the closed form", "Young-Laplace applicability", ...
        "Transport sensitivity", "Summary"}, ...
        "body", {results.status + " - " + results.statusNote, results.regression, ...
        results.gridConvergence, results.youngLaplace, results.sensitivity, results.summary});
    writeReport("PHASE6_REPORT.md", "Phase 6 - Release and Finite-Reservoir Transport", sections);
    logMessage("PASS", "P6 complete: " + results.status);
end
