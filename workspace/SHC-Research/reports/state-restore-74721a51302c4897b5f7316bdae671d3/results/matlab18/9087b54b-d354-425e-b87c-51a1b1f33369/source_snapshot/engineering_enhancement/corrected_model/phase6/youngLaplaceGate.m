function gate = youngLaplaceGate(aperture, cfg, options)
%YOUNGLAPLACEGATE Audit the assumptions behind dP = 2*gamma*cos(theta)/w.
%   GATE = YOUNGLAPLACEGATE(W, CFG) checks, before the parallel-plate capillary
%   pressure is applied, that its assumptions actually hold.
%
%   Three separate conditions
%     gravity negligible     Bond number rho*g*w^2/gamma much less than one
%     parallel-plate valid   LOCAL taper |dw/dx| much less than one
%     second curvature       a slot of finite depth h contributes a 1/h term
%                            alongside the 1/w term; when the depth is unknown
%                            that term is OMITTED and the omission is declared
%
%   The LOCAL taper is the curvature criterion. It is not the GLOBAL taper
%   (wL - w0)/wL that governs the choice of flow model. Conflating the two is a
%   category error: a crack can be locally almost parallel and globally strongly
%   tapered at the same time, which is exactly the case here.
    arguments
        aperture (1,1) double {mustBePositive}
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.LocalTaper (1,1) double = 0
        options.Depth (1,1) double = cfg.crackDepth
        options.ContactAngleDeg (1,1) double = cfg.fluidContactAngleDeg
    end
    gravity = 9.80665;
    gamma = cfg.fluidSurfaceTension;
    rho = cfg.fluidRho;

    gate.aperture = aperture;
    gate.bond = rho*gravity*aperture^2/gamma;
    gate.capillaryLength = sqrt(gamma/(rho*gravity));
    gate.gravityNegligible = gate.bond < 1e-2;
    gate.localTaper = abs(options.LocalTaper);
    gate.parallelPlateValid = gate.localTaper < 0.1;

    if isnan(options.Depth)
        gate.depthCorrection = 0;
        gate.depthNote = "depth unknown, the 1/h curvature term is OMITTED (declared)";
    else
        gate.depthCorrection = aperture/options.Depth;
        gate.depthNote = sprintf("the 1/h term is %.3e of the 1/w term", gate.depthCorrection);
    end

    theta = options.ContactAngleDeg;
    if theta < 90
        gate.wetting = "WETTING (draws in)";
    elseif theta == 90
        gate.wetting = "NEUTRAL";
    else
        gate.wetting = "NON-WETTING (blocks)";
    end
    gate.pressure = 2*gamma*cosd(theta)/aperture*(1 + gate.depthCorrection);
    if theta > 90
        gate.pressure = min(gate.pressure, 0);
    end

    gate.applicable = gate.gravityNegligible && gate.parallelPlateValid;
    if gate.applicable
        gate.verdict = "GREEN - parallel-plate Young-Laplace applicable";
    else
        gate.verdict = "AMBER - assumptions violated, full curvature required";
    end
end
