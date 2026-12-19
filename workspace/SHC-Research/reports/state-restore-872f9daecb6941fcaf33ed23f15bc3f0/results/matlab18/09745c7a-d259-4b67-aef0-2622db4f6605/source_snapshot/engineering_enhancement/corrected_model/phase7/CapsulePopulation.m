classdef CapsulePopulation
%CAPSULEPOPULATION Correlated capsule diameter and shell thickness population.
%   POP = CAPSULEPOPULATION(CFG) builds the joint distribution p(D) and p(t|D).
%
%   Diameter and shell thickness are NOT assumed independent. The correlation is
%   explicit, is supplied by the user, and is never described as calibrated:
%   EV-B05 is a single SEM measurement, so neither the thickness spread nor its
%   correlation with diameter has ever been measured.
%
%   Distribution shape is a modelling assumption (A-07). EV-E03 reports a mean
%   and a standard deviation only. The lognormal family is used because it is
%   strictly positive; a normal family would admit negative diameters and is
%   rejected. DISTRIBUTIONSHAPESENSITIVITY quantifies what that choice costs.

    properties (SetAccess = immutable)
        diameterMean (1,1) double
        diameterCv (1,1) double
        thicknessMean (1,1) double
        thicknessCv (1,1) double
        correlation (1,1) double
        statusNote (1,1) string
    end

    methods
        function obj = CapsulePopulation(cfg, options)
            arguments
                cfg (1,1) ProjectConfig = ProjectConfig()
                options.DiameterMean (1,1) double = cfg.capsuleDiameter
                options.DiameterCv (1,1) double = cfg.diameterCv
                options.ThicknessMean (1,1) double = cfg.shellThickness
                options.ThicknessCv (1,1) double = cfg.thicknessCv
                options.Correlation (1,1) double = cfg.correlationDt
            end
            guardRequire(options.DiameterMean > 0 && options.ThicknessMean > 0, ...
                "CapsulePopulation: means must be positive");
            guardRequire(options.DiameterCv >= 0 && options.DiameterCv < 1, ...
                "CapsulePopulation: diameter CV must lie in [0, 1)");
            guardRequire(options.ThicknessCv >= 0 && options.ThicknessCv < 1, ...
                "CapsulePopulation: thickness CV must lie in [0, 1)");
            guardRequire(abs(options.Correlation) <= 1, ...
                "CapsulePopulation: correlation outside [-1, 1]");
            obj.diameterMean = options.DiameterMean;
            obj.diameterCv = options.DiameterCv;
            obj.thicknessMean = options.ThicknessMean;
            obj.thicknessCv = options.ThicknessCv;
            obj.correlation = options.Correlation;
            obj.statusNote = "p(D): PARAMETRIC lognormal - EV-E03 gives mean and sd " + ...
                "only, no shape measured. p(t|D): EV-B05 is N = 1, so the thickness " + ...
                "CV and the correlation are USER-SUPPLIED SENSITIVITY INPUTS. " + ...
                "NEITHER IS CALIBRATED.";
        end

        function [diameter, thickness] = sample(obj, n, generator)
            %SAMPLE Draw N correlated capsule diameters and shell thicknesses.
            %   Correlation is imposed on the underlying Gaussian copula, then
            %   mapped through the lognormal marginals. Thickness is finally
            %   clipped to 0.49*D so that every sample stays geometrically
            %   admissible, which is why the realised thickness CV is slightly
            %   below the requested value at large correlation.
            arguments
                obj (1,1) CapsulePopulation
                n (1,1) double {mustBePositive}
                generator = RandStream("threefry", Seed=0)
            end
            n = round(n);
            z1 = randn(generator, n, 1);
            z2 = obj.correlation*z1 + sqrt(max(1 - obj.correlation^2, 0))*randn(generator, n, 1);
            diameter = obj.lognormalFrom(obj.diameterMean, obj.diameterCv, z1);
            thickness = obj.lognormalFrom(obj.thicknessMean, obj.thicknessCv, z2);
            thickness = min(thickness, 0.49*diameter);
        end

        function stats = statistics(obj, n, generator)
            %STATISTICS Summary statistics of a sample of size N.
            arguments
                obj (1,1) CapsulePopulation
                n (1,1) double {mustBePositive} = 2e5
                generator = RandStream("threefry", Seed=0)
            end
            [diameter, thickness] = sample(obj, n, generator);
            stats.n = numel(diameter);
            stats.diameterMean = mean(diameter);
            stats.diameterMedian = median(diameter);
            stats.diameterSd = std(diameter);
            stats.diameterCv = std(diameter)/mean(diameter);
            stats.diameterP05 = prctile(diameter, 5);
            stats.diameterP95 = prctile(diameter, 95);
            stats.thicknessMean = mean(thickness);
            stats.thicknessCv = std(thickness)/mean(thickness);
            stats.thicknessP95 = prctile(thickness, 95);
            correlationMatrix = corrcoef(diameter, thickness);
            stats.sampleCorrelation = correlationMatrix(1, 2);
            stats.admissible = all(thickness < 0.5*diameter);
            stats.meanStandardError = std(diameter)/sqrt(numel(diameter));
            stats.meanCi95HalfWidth = 1.96*stats.meanStandardError;
        end

        function phi = volumeFraction(obj, numberDensity, n, generator)
            %VOLUMEFRACTION Capsule volume fraction for a given number density.
            arguments
                obj (1,1) CapsulePopulation
                numberDensity (1,1) double {mustBePositive}
                n (1,1) double {mustBePositive} = 2e5
                generator = RandStream("threefry", Seed=0)
            end
            [diameter, ~] = sample(obj, n, generator);
            phi = checkVolumeFraction(numberDensity*mean(pi/6*diameter.^3));
        end
    end

    methods (Static, Access = private)
        function values = lognormalFrom(meanValue, cv, z)
            %LOGNORMALFROM Lognormal sample with the requested mean and CV.
            sigma = sqrt(log(1 + cv^2));
            mu = log(meanValue) - 0.5*sigma^2;
            values = exp(mu + sigma*z);
        end
    end
end
