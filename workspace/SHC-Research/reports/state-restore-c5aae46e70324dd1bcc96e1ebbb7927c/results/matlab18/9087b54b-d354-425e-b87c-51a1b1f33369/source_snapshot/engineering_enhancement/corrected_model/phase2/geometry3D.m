function model = geometry3D(cfg, options)
%GEOMETRY3D Three-dimensional representative volume with capsule positions.
%   MODEL = GEOMETRY3D(CFG) builds a cubic representative volume element of
%   edge CFG.rveSize containing a hard-core capsule population and a planar
%   crack at mid-height. Capsule centres come from RSAHARDCORE, so the exclusion
%   distance and the pair-correlation estimator share one metric.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.ExclusionFactor (1,1) double {mustBePositive} = 1.5
        options.Seed (1,1) double = cfg.seed
    end
    L = cfg.rveSize;
    targetCount = round(cfg.numberDensity*L^3);
    guardRequire(targetCount >= 1, ...
        "geometry3D: number density and RVE size give fewer than one capsule");
    generator = RandStream("threefry", Seed=options.Seed);
    centres = rsaHardCore(targetCount, L, options.ExclusionFactor*cfg.capsuleDiameter, ...
        Generator=generator);

    model.edgeLength = L;
    model.targetCount = targetCount;
    model.placedCount = size(centres, 1);
    model.centres = centres;
    model.crackPlaneZ = L/2;
    model.capsuleRadius = cfg.capsuleOuterRadius;
    model.volumeFraction = checkVolumeFraction( ...
        model.placedCount*4/3*pi*cfg.capsuleOuterRadius^3/L^3);
    model.packingAchieved = model.placedCount/targetCount;
    model.units = "m";
end
