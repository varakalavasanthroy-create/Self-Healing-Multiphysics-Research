function benchmarks = regressionBenchmarks()
%REGRESSIONBENCHMARKS Mandatory frozen regression values for the digital twin.
%   BENCHMARKS = REGRESSIONBENCHMARKS() returns the pre-registered values that
%   every run must reproduce. These are frozen. If a new result differs, the
%   correct response is to STOP and investigate the change, never to overwrite
%   the benchmark.
%
%   Provenance: these values come from the independently verified reference
%   implementation of the corrected physics, and were reproduced here by the
%   MATLAB implementation without tuning.
    benchmarks.sigma1CrackTipMPa = 16.8009;
    benchmarks.sigma1RemoteMPa = 5.5829;
    benchmarks.c2CrackTipMPa = 0.4960;
    benchmarks.c2RemoteMPa = -0.4188;
    benchmarks.fillLengthMicron = 100.153;
    benchmarks.fillLengthOverD = 2.486;
    benchmarks.partialReleaseFillOverD = 1.404;
    benchmarks.reynolds = 4.59e-2;
    benchmarks.bond = 1.22e-5;
    benchmarks.capillary = 1.47e-2;
    benchmarks.damkohler = 3.46e-7;
    benchmarks.continuityResidual = 1.67e-16;
    benchmarks.legendreResidual = 5e-16;
    benchmarks.relativeTolerance = 5e-4;
    benchmarks.groupTolerance = 5e-3;
    benchmarks.frozen = true;
    benchmarks.note = "Original prescribed-aperture Mode I mechanics and fully supplied liquid transport regression anchors. They do not certify corrected population normalization, physical rupture events, whole-target coverage, or independent flux balance.";
end
