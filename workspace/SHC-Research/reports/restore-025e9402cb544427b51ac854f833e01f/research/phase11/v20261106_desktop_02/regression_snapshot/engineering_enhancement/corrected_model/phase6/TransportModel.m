classdef TransportModel
%TRANSPORTMODEL Finite-reservoir capillary transport along a tapered crack.
%   TR = TRANSPORTMODEL(CFG) builds the transport model for a released healing
%   agent advancing along an LEFM crack of aperture w(x) = k*sqrt(x).
%
%   Physics
%     The flow is a lubrication flow driven by the capillary pressure at the
%     advancing front and resisted by viscosity over the whole filled region.
%     For a steady flow rate Q through [x0, L]
%
%         integral_{x0}^{L} 12*mu*Q/w(x)^3 dx = deltaP_capillary(L)
%
%     The resistance is DISTRIBUTED over the filled length. Evaluating it as
%     though the whole crack had the aperture w(L), which reduces the integral
%     to a single w(L)^2 factor, is obsolete and is not used here: it discards
%     the fact that the narrow region near the front dominates the resistance.
%
%     Carrying out the integral for w = k*sqrt(x) gives
%
%         Q = deltaP*k^3/(24*mu*(x0^(-1/2) - L^(-1/2)))
%
%     and, with dV/dt = Q and V(L) = (2/3)*k*(L^(3/2) - x0^(3/2))*depth,
%
%         dt/dL = L*(x0^(-1/2) - L^(-1/2))/A,   A = gamma*cos(theta)*k/(12*mu)
%
%   Why the integration marches in L, not in t
%     dL/dt diverges as L approaches x0. Marching in time therefore starts at an
%     integrable singularity and any explicit scheme loses accuracy exactly where
%     the front moves fastest. dt/dL is regular everywhere and tends to zero at
%     L = x0, so marching in L removes the singularity entirely and admits a
%     closed-form check.
%
%   Finite reservoir
%     A capsule holds a finite volume. Integration halts when the released volume
%     reaches the available volume, which is a hard clamp on L. This is what
%     makes the EXTENT reservoir-limited while the RATE stays capillary-driven
%     and viscous-resisted.
%
%   Non-wetting fluid
%     For a contact angle at or above 90 degrees the capillary pressure does not
%     draw fluid in, so the front does not advance and the model returns zero
%     fill length rather than a negative flow rate.

    properties (SetAccess = immutable)
        apertureScale (1,1) double      % k, m^0.5
        frontStart (1,1) double         % x0, m  BOUNDARY CONDITION, not a result
        viscosity (1,1) double          % Pa*s
        surfaceTension (1,1) double     % N/m
        contactAngleDeg (1,1) double    % deg
        coreVolume (1,1) double         % m^3
        depth (1,1) double              % m
        evacuationEfficiency (1,1) double
        volumeLoss (1,1) double         % m^3
        availableVolume (1,1) double    % m^3
        nonWetting (1,1) logical
    end

    methods
        function obj = TransportModel(cfg, options)
            arguments
                cfg (1,1) ProjectConfig = ProjectConfig()
                options.ApertureScale (1,1) double = cfg.crackApertureScale
                options.FrontStart (1,1) double = cfg.crackFrontStart
                options.Viscosity (1,1) double = cfg.fluidViscosity
                options.SurfaceTension (1,1) double = cfg.fluidSurfaceTension
                options.ContactAngleDeg (1,1) double = cfg.fluidContactAngleDeg
                options.CoreVolume (1,1) double = cfg.coreVolume
                options.Depth (1,1) double = cfg.crackDepth
                options.EvacuationEfficiency (1,1) double = 1.0
                options.VolumeLoss (1,1) double = 0.0
            end
            guardRequire(options.ApertureScale > 0, "TransportModel: aperture scale must be > 0");
            guardRequire(options.FrontStart > 0, "TransportModel: front start must be > 0");
            guardRequire(options.Viscosity > 0, "TransportModel: viscosity must be > 0");
            guardRequire(options.CoreVolume >= 0, "TransportModel: core volume must be >= 0");
            guardRequire(options.Depth > 0 && isfinite(options.Depth), "TransportModel: positive finite depth required");
            guardRequire(options.EvacuationEfficiency >= 0 && options.EvacuationEfficiency <= 1, "TransportModel: evacuation efficiency outside [0,1]");
            guardRequire(options.VolumeLoss >= 0, "TransportModel: volume loss must not be negative");
            obj.apertureScale = options.ApertureScale;
            obj.frontStart = options.FrontStart;
            obj.viscosity = options.Viscosity;
            obj.surfaceTension = options.SurfaceTension;
            obj.contactAngleDeg = options.ContactAngleDeg;
            obj.coreVolume = options.CoreVolume;
            obj.depth = options.Depth;
            obj.evacuationEfficiency = options.EvacuationEfficiency;
            obj.volumeLoss = options.VolumeLoss;
            obj.availableVolume = options.EvacuationEfficiency*options.CoreVolume - options.VolumeLoss;
            guardRequire(obj.availableVolume >= 0, "TransportModel: available volume is negative");
            obj.nonWetting = options.ContactAngleDeg >= 90;
        end

        function w = aperture(obj, x)
            %APERTURE Crack aperture at position x, clamped at closure.
            w = crackAperture(obj.apertureScale*sqrt(max(x, 0)));
        end

        function V = volumeOfLength(obj, L)
            %VOLUMEOFLENGTH Filled volume between the front start and L.
            V = (2/3)*obj.apertureScale*(L.^1.5 - obj.frontStart^1.5)*obj.depth;
        end

        function L = lengthOfVolume(obj, V)
            %LENGTHOFVOLUME Front position holding the given filled volume.
            L = (V./(obj.depth*(2/3)*obj.apertureScale) + obj.frontStart^1.5).^(2/3);
            L(V == 0) = obj.frontStart; % exact zero-supply limit, avoiding roundoff at the singular inlet
        end

        function A = mobility(obj)
            %MOBILITY Grouped capillary-over-viscous constant gamma*cos(theta)*k/(12*mu).
            A = obj.surfaceTension*cosd(obj.contactAngleDeg)*obj.apertureScale/(12*obj.viscosity);
        end

        function value = timeDerivativeOfLength(obj, L)
            %TIMEDERIVATIVEOFLENGTH dt/dL, regular everywhere including L = x0.
            if obj.nonWetting
                value = Inf;
                return
            end
            value = L.*(obj.frontStart^-0.5 - L.^-0.5)/obj.mobility();
        end

        function t = exactTime(obj, L)
            %EXACTTIME Closed-form time to reach front position L.
            %   Integrating dt/dL analytically gives
            %     t(L) = [x0^(-1/2)*(L^2 - x0^2)/2 - (2/3)*(L^(3/2) - x0^(3/2))]/A
            %   This is an independent recomputation used to check the marching
            %   integrator, not a rearrangement of it.
            x0 = obj.frontStart;
            t = (x0^-0.5*(L.^2 - x0^2)/2 - (2/3)*(L.^1.5 - x0^1.5))/obj.mobility();
        end

        function p = capillaryPressure(obj, L)
            %CAPILLARYPRESSURE Young-Laplace pressure at the advancing front.
            p = 2*obj.surfaceTension*cosd(obj.contactAngleDeg)./obj.aperture(L);
            if obj.nonWetting
                p = min(p, 0);
            end
        end

        function Q = flowRate(obj, L)
            %FLOWRATE Volumetric lubrication flow rate, m^3/s.
            % At the singular initial position x0 the reporting convention is zero;
            % interior values represent the quasisteady capillary model.
            if obj.nonWetting
                Q = zeros(size(L));
                return
            end
            denominator = obj.frontStart^-0.5 - L.^-0.5;
            Q = zeros(size(L));
            valid = denominator > 0;
            deltaP = obj.capillaryPressure(L);
            Q(valid) = obj.depth*deltaP(valid)*obj.apertureScale^3./(24*obj.viscosity*denominator(valid));
        end

        function q = flowRatePerWidth(obj, L)
            %FLOWRATEPERWIDTH Flux per out-of-plane width, m^2/s.
            q = obj.flowRate(L)/obj.depth;
        end

        function Q = independentFlowRate(obj, L)
            % Independent spatial resistance quadrature, with SI volume units.
            Q = arrayfun(@(ell) obj.depth*obj.capillaryPressure(ell)/ ...
                (12*obj.viscosity*integral(@(x) 1./obj.aperture(x).^3, ...
                obj.frontStart, ell, RelTol=1e-9, AbsTol=0)), L);
        end

        function [time, position, ledger] = run(obj, options)
            %RUN March the front in L with RK4 until the reservoir is exhausted.
            arguments
                obj (1,1) TransportModel
                options.Steps (1,1) double {mustBePositive} = 8000
                options.EndTime (1,1) double = Inf
                options.GelTime (1,1) double = Inf
                options.EndLength (1,1) double = NaN
            end
            if obj.availableVolume == 0
                time = 0; position = obj.frontStart;
                ledger = obj.buildLedger(position, time, "NO_SUPPLY");
                return
            end
            reservoirLength = obj.lengthOfVolume(obj.availableVolume);
            if isnan(options.EndLength)
                finalLength = reservoirLength;
            else
                finalLength = min(reservoirLength, options.EndLength);
            end
            if obj.nonWetting
                time = 0;
                position = obj.frontStart;
                ledger = obj.buildLedger(obj.frontStart, 0, "NON_WETTING");
                return
            end

            stopReason = "RESERVOIR_EXHAUSTED";
            if ~isnan(options.EndLength) && options.EndLength < reservoirLength
                stopReason = "DOMAIN_END";
            end
            timeLimit = min(options.EndTime, options.GelTime);
            if isfinite(timeLimit) && obj.exactTime(finalLength) > timeLimit
                if timeLimit <= 0
                    finalLength = obj.frontStart;
                else
                    finalLength = fzero(@(ell) obj.exactTime(ell)-timeLimit, ...
                        [obj.frontStart, finalLength]);
                end
                if options.GelTime <= options.EndTime, stopReason = "GELLED";
                else, stopReason = "T_END"; end
            end
            if finalLength <= obj.frontStart
                time = 0; position = obj.frontStart;
                ledger = obj.buildLedger(position, time, stopReason);
                return
            end
            steps = round(options.Steps);
            positions = linspace(obj.frontStart, finalLength, steps + 1);
            h = positions(2) - positions(1);
            timeSeries = zeros(steps + 1, 1);
            t = 0;
            lastIndex = steps + 1;
            for i = 1:steps
                L = positions(i);
                k1 = obj.timeDerivativeOfLength(max(L, obj.frontStart));
                k2 = obj.timeDerivativeOfLength(L + 0.5*h);
                k3 = k2;
                k4 = obj.timeDerivativeOfLength(L + h);
                t = t + (h/6)*(k1 + 2*k2 + 2*k3 + k4);
                timeSeries(i + 1) = t;
                if t >= options.GelTime
                    stopReason = "GELLED";
                    lastIndex = i + 1;
                    break
                end
                if t >= options.EndTime
                    stopReason = "T_END";
                    lastIndex = i + 1;
                    break
                end
            end
            time = timeSeries(1:lastIndex);
            position = positions(1:lastIndex)';
            ledger = obj.buildLedger(position(end), time(end), stopReason);
        end

        function ledger = buildLedger(obj, finalLength, finalTime, stopReason)
            %BUILDLEDGER Mass ledger with an exact conservation residual.
            if obj.availableVolume == 0
                finalLength = obj.frontStart; finalTime = 0; stopReason = "NO_SUPPLY";
            end
            releasedVolume = obj.volumeOfLength(finalLength);
            ledger.initialVolume = obj.coreVolume;
            ledger.releasedVolume = releasedVolume;
            ledger.remainingVolume = obj.coreVolume - releasedVolume - obj.volumeLoss;
            ledger.lostVolume = obj.volumeLoss;
            ledger.availableVolume = obj.availableVolume;
            ledger.finalLength = finalLength;
            ledger.fillLength = finalLength - obj.frontStart;
            ledger.finalTime = finalTime;
            ledger.stopReason = stopReason;
            ledger.algebraicResidual = ledger.initialVolume - ...
                (ledger.remainingVolume + ledger.releasedVolume + ledger.lostVolume);
            if finalLength > obj.frontStart && ~obj.nonWetting
                ledger.fluxIntegratedVolume = integral(@(ell) ...
                    obj.independentFlowRate(ell).*obj.timeDerivativeOfLength(ell), ...
                    obj.frontStart, finalLength, RelTol=1e-8, AbsTol=1e-24);
            else
                ledger.fluxIntegratedVolume = 0;
            end
            ledger.residual = releasedVolume-ledger.fluxIntegratedVolume;
            ledger.absoluteToleranceM3 = 1e-24;
            ledger.relativeTolerance = 1e-7;
            ledger.relativeResidual = abs(ledger.residual)/max(obj.coreVolume, realmin);
            tolerance = ledger.absoluteToleranceM3 + ledger.relativeTolerance*obj.coreVolume;
            ledger.conserved = abs(ledger.residual) <= tolerance && ...
                abs(ledger.algebraicResidual) <= tolerance;
            ledger.nonNegative = ledger.remainingVolume >= -tolerance;
            ledger.frontSpeed = ledger.fillLength/max(finalTime, eps);
        end
    end
end
