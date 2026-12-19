function sweep = transportSensitivity(cfg, options)
%TRANSPORTSENSITIVITY One-at-a-time sweep of the transport controls.
%   SWEEP = TRANSPORTSENSITIVITY(CFG) varies viscosity, surface tension,
%   aperture scale, reservoir volume and contact angle, and reports the
%   resulting transport time and fill length.
%
%   The pattern this exposes is the central transport result: viscosity and
%   surface tension move the TIME but leave the fill length untouched, because
%   the extent is set by the reservoir; only the reservoir volume and the
%   aperture scale move the EXTENT.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Factors (1,:) double = [0.5, 1.0, 2.0]
        options.ContactAngles (1,:) double = [5, 25, 45, 70, 85]
    end
    baseline = runCase(cfg, "none", 1);
    parameters = ["fluidViscosity", "fluidSurfaceTension", "crackApertureScale"];
    parameterName = strings(0, 1);
    factor = zeros(0, 1);
    transportTime = zeros(0, 1);
    fillOverD = zeros(0, 1);
    for p = parameters
        for f = options.Factors
            record = runCase(cfg, p, f);
            parameterName(end + 1, 1) = p; %#ok<AGROW>
            factor(end + 1, 1) = f; %#ok<AGROW>
            transportTime(end + 1, 1) = record.time; %#ok<AGROW>
            fillOverD(end + 1, 1) = record.fillOverD; %#ok<AGROW>
        end
    end
    for f = options.Factors
        record = runCase(cfg, "reservoir", f);
        parameterName(end + 1, 1) = "coreVolume"; %#ok<AGROW>
        factor(end + 1, 1) = f; %#ok<AGROW>
        transportTime(end + 1, 1) = record.time; %#ok<AGROW>
        fillOverD(end + 1, 1) = record.fillOverD; %#ok<AGROW>
    end
    for angle = options.ContactAngles
        record = runCase(cfg, "contactAngle", angle);
        parameterName(end + 1, 1) = "contactAngleDeg"; %#ok<AGROW>
        factor(end + 1, 1) = angle; %#ok<AGROW>
        transportTime(end + 1, 1) = record.time; %#ok<AGROW>
        fillOverD(end + 1, 1) = record.fillOverD; %#ok<AGROW>
    end
    relativeFillChange = (fillOverD - baseline.fillOverD)/baseline.fillOverD;
    sweep = table(parameterName, factor, transportTime, fillOverD, relativeFillChange);
    sweep.Properties.UserData = baseline;
end

function record = runCase(cfg, parameter, value)
%RUNCASE Execute one transport case with a single perturbed control.
    switch parameter
        case "none"
            transport = TransportModel(cfg);
        case "reservoir"
            transport = TransportModel(cfg, CoreVolume=cfg.coreVolume*value);
        case "contactAngle"
            transport = TransportModel(cfg, ContactAngleDeg=value);
        case "fluidViscosity"
            transport = TransportModel(cfg, Viscosity=cfg.fluidViscosity*value);
        case "fluidSurfaceTension"
            transport = TransportModel(cfg, SurfaceTension=cfg.fluidSurfaceTension*value);
        case "crackApertureScale"
            transport = TransportModel(cfg, ApertureScale=cfg.crackApertureScale*value);
        otherwise
            error("SHM:unknownSweepParameter", "unknown sweep parameter %s", parameter);
    end
    [~, ~, ledger] = run(transport, Steps=6000);
    record.time = ledger.finalTime;
    record.fillOverD = ledger.fillLength/cfg.capsuleDiameter;
    record.ledger = ledger;
end
