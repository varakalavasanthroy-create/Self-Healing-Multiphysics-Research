function groups = dimensionlessGroups(transport, ledger, cfg)
%DIMENSIONLESSGROUPS Dimensionless diagnostics for this executed transport case.
% Re, Bo, Ca and t_transport/t_gel describe the configured run; the stop reason
% identifies reservoir exhaustion, domain exit, gel time or a reporting horizon.
% No one regime is imposed for every material/geometry combination.
    arguments
        transport (1,1) TransportModel
        ledger (1,1) struct
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    gravity = 9.80665;
    frontSpeed = ledger.fillLength/max(ledger.finalTime, eps);
    apertureAtFront = transport.aperture(ledger.finalLength);
    apertureAtStart = transport.aperture(transport.frontStart);

    groups.frontSpeed = frontSpeed;
    groups.apertureAtFront = apertureAtFront;
    groups.capillary = transport.viscosity*frontSpeed/transport.surfaceTension;
    groups.bond = cfg.fluidRho*gravity*apertureAtFront^2/transport.surfaceTension;
    groups.reynolds = cfg.fluidRho*frontSpeed*apertureAtFront/transport.viscosity;
    groups.damkohler = ledger.finalTime/cfg.gelTime;
    groups.localTaper = apertureAtFront/(2*ledger.finalLength);
    groups.globalTaper = (apertureAtFront - apertureAtStart)/apertureAtFront;
    groups.gelTime = cfg.gelTime;
    groups.transportTime = ledger.finalTime;

    groups.stokesValid = groups.reynolds < 1;
    groups.gravityNegligible = groups.bond < 1e-2;
    groups.gelationLimited = groups.damkohler > 0.1;
    groups.extentControl = ledger.stopReason;
    groups.rateControl = "CAPILLARY-DRIVEN, VISCOUS-RESISTED";
    groups.regime = sprintf("Stop condition: %s; Da = %.3e. Regime statements apply to this configured case only.", ...
        ledger.stopReason, groups.damkohler);
end
