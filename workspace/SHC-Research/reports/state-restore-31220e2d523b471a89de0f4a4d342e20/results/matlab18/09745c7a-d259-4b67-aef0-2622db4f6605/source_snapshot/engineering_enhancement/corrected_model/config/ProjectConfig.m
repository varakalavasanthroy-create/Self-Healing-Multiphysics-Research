classdef ProjectConfig
%PROJECTCONFIG Single authoritative configuration for the self-healing digital twin.
%   CFG = PROJECTCONFIG() returns the canonical project configuration.
%   CFG = PROJECTCONFIG(Name=Value) overrides run-control settings.
%
%   Every physical parameter is a primitive property; every quantity that can
%   be derived from another is a Dependent property, so no module can hold a
%   stale or independently-defined copy of a value.
%
%   Run controls
%     McSamples        Monte Carlo sample count N (supports 1e2 ... 1e6)
%     McLevels         convergence ladder of sample counts
%     Seed             master random seed
%     AnimationFrames  frames per animation (reduced for remote runs)
%     FullResolution   true selects full-resolution sweeps and animations
%
%   Example
%     cfg = ProjectConfig();
%     cfg.mcN = 1e6;   % full local high-resolution reproducibility run
%
%   See also PARAMETERREGISTRY, VALIDATECONFIG.

    properties
        % --- epoxy matrix -------------------------------------------------
        matrixE (1,1) double {mustBePositive} = 3.40e9        % Pa
        matrixNu (1,1) double = 0.35                          % -
        matrixKIc (1,1) double {mustBePositive} = 0.55e6      % Pa*sqrt(m)
        matrixRho (1,1) double {mustBePositive} = 1150        % kg/m^3

        % --- PMMA shell ---------------------------------------------------
        shellE (1,1) double {mustBePositive} = 3.12e9         % Pa
        shellNu (1,1) double = 0.37                           % -
        shellSigma0Range (1,2) double = [40e6, 400e6]         % Pa  (DG-01)
        shellWeibullMRange (1,2) double = [1.5, 8.0]          % -   (DG-02)
        shellSigma0Nominal (1,1) double {mustBePositive} = 120e6  % Pa sensitivity centre
        shellDeterministicStrength (1,1) double = NaN % Pa; requires independent calibration
        shellWeibullMNominal (1,1) double {mustBePositive} = 4.0   % - sensitivity centre

        % --- healing-agent core -------------------------------------------
        coreBulkModulus (1,1) double {mustBePositive} = 1.5e9 % Pa
        coreRho (1,1) double {mustBePositive} = 980           % kg/m^3

        % --- capsule geometry ---------------------------------------------
        capsuleDiameter (1,1) double {mustBePositive} = 40.28e-6  % m
        shellThickness (1,1) double {mustBePositive} = 2.38e-6    % m

        % --- crack --------------------------------------------------------
        prescribedCrackApertureScale (1,1) double {mustBePositive} = 26e-6/sqrt(5e-3) % m^0.5
        crackApertureMode (1,1) string = "prescribed_unvalidated" % or derived_plane_strain
        fluidGrade (1,1) string = "unspecified"
        fluidPhaseState (1,1) string = "ASSUMED_LIQUID" % sensitivity assumption; not a grade phase measurement
        crackFrontStart (1,1) double {mustBePositive} = 201e-6     % m  boundary condition
        crackMouthPosition (1,1) double {mustBePositive} = 5e-3    % m
        loadRatioKIoverKIc (1,1) double {mustBePositive} = 0.766   % -
        capsuleDistanceOverD (1,1) double {mustBePositive} = 5.0   % -
        remoteStress (1,1) double {mustBePositive} = 3e6           % Pa

        % --- healing-agent fluid (DCPD working point) ---------------------
        fluidViscosity (1,1) double {mustBePositive} = 8e-3        % Pa*s  (DG-14 band centre)
        fluidSurfaceTension (1,1) double {mustBePositive} = 0.032  % N/m   (DG-12 band centre)
        fluidContactAngleDeg (1,1) double = 25.0                   % deg   (DG-13 band centre)
        fluidRho (1,1) double {mustBePositive} = 980               % kg/m^3
        gelTime (1,1) double {mustBePositive} = 4931               % s
        temperature (1,1) double {mustBePositive} = 298.15         % K

        % --- capsule population -------------------------------------------
        diameterCv (1,1) double {mustBeNonnegative} = 0.25         % -
        thicknessCv (1,1) double {mustBeNonnegative} = 0.30        % -
        correlationDt (1,1) double = 0.6                           % -  USER INPUT
        numberDensity (1,1) double {mustBePositive} = 1.0e12       % 1/m^3
        rveSize (1,1) double {mustBePositive} = 400e-6             % m

        % --- run control ---------------------------------------------------
        mcN (1,1) double {mustBePositive} = 1e5
        mcLevels (1,:) double = [1e2, 1e3, 1e4, 1e5]
        seed (1,1) double = 20260918
        animationFrames (1,1) double {mustBePositive} = 60
        fullResolution (1,1) logical = false
        nTheta (1,1) double {mustBePositive} = 721
        nRadial (1,1) double {mustBePositive} = 41
        transportSteps (1,1) double {mustBePositive} = 8000
    end

    properties (Dependent)
        crackApertureScale     % m^0.5: derived or explicitly prescribed
        capsuleOuterRadius    % m
        capsuleInnerRadius    % m
        coreVolume            % m^3
        shellVolume           % m^3
        crackDepth            % m  out-of-plane slot depth used by transport
        stressIntensity       % Pa*sqrt(m)
        crackTipDistance      % m
        configId              % char, content hash of the physical parameters
    end

    methods
        function obj = ProjectConfig(options)
            arguments
                options.McSamples (1,1) double {mustBePositive} = 1e5
                options.McLevels (1,:) double = [1e2, 1e3, 1e4, 1e5]
                options.Seed (1,1) double = 20260918
                options.AnimationFrames (1,1) double {mustBePositive} = 60
                options.FullResolution (1,1) logical = false
            end
            obj.mcN = options.McSamples;
            obj.mcLevels = options.McLevels;
            obj.seed = options.Seed;
            obj.animationFrames = options.AnimationFrames;
            obj.fullResolution = options.FullResolution;
            if obj.fullResolution
                obj.mcN = max(obj.mcN, 1e6);
                obj.mcLevels = [1e2, 1e3, 1e4, 1e5, 1e6];
                obj.animationFrames = max(obj.animationFrames, 240);
            end
            obj = validate(obj);
        end

        function value = get.crackApertureScale(obj)
            if obj.crackApertureMode == "derived_plane_strain"
                value = 8*(1-obj.matrixNu^2)*obj.stressIntensity/(obj.matrixE*sqrt(2*pi));
            elseif obj.crackApertureMode == "prescribed_unvalidated"
                value = obj.prescribedCrackApertureScale;
            else
                error("ProjectConfig:ApertureMode", "Unknown aperture mode");
            end
        end

        function obj = set.crackApertureScale(obj, value)
            validateattributes(value, {'double'}, {'scalar', 'positive', 'finite'});
            obj.prescribedCrackApertureScale = value;
            obj.crackApertureMode = "prescribed_unvalidated";
        end

        function value = get.capsuleOuterRadius(obj)
            value = obj.capsuleDiameter/2;
        end

        function value = get.capsuleInnerRadius(obj)
            value = obj.capsuleOuterRadius - obj.shellThickness;
        end

        function value = get.coreVolume(obj)
            value = 4/3*pi*obj.capsuleInnerRadius^3;
        end

        function value = get.shellVolume(obj)
            value = 4/3*pi*(obj.capsuleOuterRadius^3 - obj.capsuleInnerRadius^3);
        end

        function value = get.crackDepth(obj)
            % Out-of-plane slot depth is taken as the capsule diameter: the
            % released reservoir spreads over a band of order D. Declared
            % ASSUMPTION (A-06), not a measurement.
            value = obj.capsuleDiameter;
        end

        function value = get.stressIntensity(obj)
            value = obj.loadRatioKIoverKIc*obj.matrixKIc;
        end

        function value = get.crackTipDistance(obj)
            value = obj.capsuleDistanceOverD*obj.capsuleDiameter;
        end

        function value = get.configId(obj)
            % Include every primitive, including controls and evidence assumptions.
            names = sort(properties(obj));
            payload = struct();
            for i = 1:numel(names)
                name = names{i};
                if strcmp(name, 'configId'), continue; end
                payload.(name) = obj.(name);
            end
            canonical = jsonencode(payload);
            md = java.security.MessageDigest.getInstance('SHA-256');
            md.update(uint8(unicode2native(canonical, 'UTF-8')));
            bytes = typecast(md.digest(), 'uint8');
            value = "CFG-" + lower(string(reshape(dec2hex(bytes,2).',1,[])));
        end

        function obj = validate(obj)
            %VALIDATE Check every physical admissibility condition. Fails loudly.
            guardRequire(any(obj.crackApertureMode == ["prescribed_unvalidated", "derived_plane_strain"]), "unknown aperture mode");
            guardRequire(isnan(obj.shellDeterministicStrength) || ...
                (isfinite(obj.shellDeterministicStrength) && obj.shellDeterministicStrength > 0), ...
                "deterministic strength must be positive finite or NaN when uncalibrated");
            checkPoisson(obj.matrixNu, "matrixNu");
            checkPoisson(obj.shellNu, "shellNu");
            checkGeometry(obj.capsuleOuterRadius, obj.shellThickness);
            guardRequire(obj.shellSigma0Range(1) < obj.shellSigma0Range(2), ...
                "shellSigma0Range must be increasing");
            guardRequire(obj.shellWeibullMRange(1) < obj.shellWeibullMRange(2), ...
                "shellWeibullMRange must be increasing");
            guardRequire(obj.diameterCv < 1 && obj.thicknessCv < 1, ...
                "coefficients of variation must be < 1 for lognormal sampling");
            guardRequire(abs(obj.correlationDt) <= 1, "correlationDt outside [-1,1]");
            guardRequire(obj.crackFrontStart < obj.crackMouthPosition, ...
                "crack front start must lie inside the crack");
            guardRequire(obj.mcN >= 1e2 && obj.mcN <= 1e7, ...
                "mcN outside the supported range [1e2, 1e7]");
            guardRequire(obj.fluidContactAngleDeg >= 0 && obj.fluidContactAngleDeg <= 180, ...
                "contact angle must lie in [0, 180] degrees");
        end

        function s = toStruct(obj)
            %TOSTRUCT Grouped read-only view used by reports and legacy naming.
            s.completeConfiguration = struct();
            names = properties(obj);
            for i = 1:numel(names)
                if strcmp(names{i}, "configId"), continue; end
                s.completeConfiguration.(names{i}) = obj.(names{i});
            end
            s.configId = obj.configId;
            s.modelRevision = "corrected-original-baseline-2026-10-30";
            s.PMMA = struct("E", obj.shellE, "nu", obj.shellNu, ...
                "sigma0Range", obj.shellSigma0Range, "WeibullMRange", obj.shellWeibullMRange);
            s.epoxy = struct("E", obj.matrixE, "nu", obj.matrixNu, "KIc", obj.matrixKIc);
            s.core = struct("K", obj.coreBulkModulus, "rho", obj.coreRho, "V", obj.coreVolume);
            s.geometry = struct("D", obj.capsuleDiameter, "R", obj.capsuleOuterRadius, ...
                "Ri", obj.capsuleInnerRadius, "t", obj.shellThickness);
            s.crack = struct("k", obj.crackApertureScale, "x0", obj.crackFrontStart, ...
                "L", obj.crackMouthPosition, "depth", obj.crackDepth, ...
                "w0", obj.crackApertureScale*sqrt(obj.crackFrontStart), ...
                "wL", obj.crackApertureScale*sqrt(obj.crackMouthPosition));
            s.fluid = struct("mu", obj.fluidViscosity, "gamma", obj.fluidSurfaceTension, ...
                "theta", obj.fluidContactAngleDeg, "rho", obj.fluidRho);
            s.population = struct("correlation", obj.correlationDt, ...
                "Dcv", obj.diameterCv, "tcv", obj.thicknessCv, "n", obj.numberDensity);
            s.mc = struct("N", obj.mcN, "levels", obj.mcLevels, "seed", obj.seed);
        end
    end
end
