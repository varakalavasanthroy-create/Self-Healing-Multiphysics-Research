function maps = designMaps(cfg, options)
%DESIGNMAPS Two-dimensional design maps over the engineering variables.
%   MAPS = DESIGNMAPS(CFG) evaluates the model on grids in the planes that a
%   designer actually works in: diameter against spacing, shell thickness
%   against rupture probability, capsule density against healing coverage,
%   reservoir volume against fill length, crack aperture against transport
%   distance, and applied load against rupture probability.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.GridPoints (1,1) double {mustBePositive} = 45
    end
    n = options.GridPoints;
    diameters = linspace(15e-6, 90e-6, n);
    thicknesses = linspace(0.8e-6, 6e-6, n);
    densities = logspace(log10(2e11), log10(4e12), n);
    apertureScales = linspace(2.0e-4, 5.0e-4, n);
    loadRatios = linspace(0.2, 1.0, n);

    % --- diameter against spacing ---------------------------------------------
    spacing = (1./densities).^(1/3);
    [diameterGrid, spacingGrid] = ndgrid(diameters, spacing);
    coverageMap = zeros(size(diameterGrid));
    volumeFractionMap = zeros(size(diameterGrid));
    for i = 1:n
        for j = 1:n
            density = 1/spacing(j)^3;
            [~, metrics] = designObjective([diameters(i), cfg.shellThickness, density], cfg);
            coverageMap(i, j) = metrics.coverage;
            volumeFractionMap(i, j) = metrics.volumeFraction;
        end
    end
    maps.diameterSpacing = struct("diameter", diameters, "spacing", spacing, ...
        "coverage", coverageMap, "volumeFraction", volumeFractionMap, ...
        "diameterGrid", diameterGrid, "spacingGrid", spacingGrid);

    % --- shell thickness against rupture probability --------------------------
    ruptureCurve = zeros(n, 1);
    stressCurve = zeros(n, 1);
    for i = 1:n
        thickness = thicknesses(i);
        if thickness > .225*cfg.capsuleDiameter || thickness < .006*cfg.capsuleDiameter
            ruptureCurve(i) = NaN; stressCurve(i) = NaN; continue
        end
        [~, metrics] = designObjective([cfg.capsuleDiameter, thickness, cfg.numberDensity], cfg);
        ruptureCurve(i) = metrics.ruptureProbability;
        stressCurve(i) = metrics.shellStress;
    end
    maps.thicknessRupture = table(thicknesses(:), stressCurve, ruptureCurve, ...
        VariableNames=["thickness", "shellStress", "ruptureProbability"]);

    % --- capsule density against healing coverage -----------------------------
    coverageByDensity = zeros(n, 1);
    volumeFractionByDensity = zeros(n, 1);
    for i = 1:n
        [~, metrics] = designObjective([cfg.capsuleDiameter, cfg.shellThickness, densities(i)], cfg);
        coverageByDensity(i) = metrics.coverage;
        volumeFractionByDensity(i) = metrics.volumeFraction;
    end
    maps.densityCoverage = table(densities(:), coverageByDensity, volumeFractionByDensity, ...
        VariableNames=["numberDensity", "coverage", "volumeFraction"]);

    % --- reservoir volume against fill length ---------------------------------
    volumeFactors = linspace(0.1, 3, n);
    fillByVolume = zeros(n, 1);
    for i = 1:n
        transport = TransportModel(cfg, CoreVolume=cfg.coreVolume*volumeFactors(i));
        fillByVolume(i) = (lengthOfVolume(transport, transport.availableVolume) - ...
            transport.frontStart)/cfg.capsuleDiameter;
    end
    maps.reservoirFill = table(volumeFactors(:)*cfg.coreVolume, fillByVolume, ...
        VariableNames=["reservoirVolume", "fillOverD"]);

    % --- crack aperture against transport distance ----------------------------
    fillByAperture = zeros(n, 1);
    timeByAperture = zeros(n, 1);
    for i = 1:n
        transport = TransportModel(cfg, ApertureScale=apertureScales(i));
        finalLength = lengthOfVolume(transport, transport.availableVolume);
        fillByAperture(i) = (finalLength - transport.frontStart)/cfg.capsuleDiameter;
        timeByAperture(i) = exactTime(transport, finalLength);
    end
    maps.apertureTransport = table(apertureScales(:), fillByAperture, timeByAperture, ...
        VariableNames=["apertureScale", "fillOverD", "transportTime"]);

    % --- applied load against rupture probability -----------------------------
    ruptureByLoad = zeros(n, 1);
    stressByLoad = zeros(n, 1);
    lowerBand = zeros(n, 1);
    upperBand = zeros(n, 1);
    coefficient = shellStressCoefficient(cfg.shellThickness/cfg.capsuleOuterRadius, cfg);
    for i = 1:n
        local = cfg;
        local.loadRatioKIoverKIc = loadRatios(i);
        local = validate(local);
        stress = coefficient*local.stressIntensity/sqrt(2*pi*local.crackTipDistance);
        band = ruptureProbability(stress, cfg);
        stressByLoad(i) = stress;
        ruptureByLoad(i) = band.nominal;
        lowerBand(i) = band.lower;
        upperBand(i) = band.upper;
    end
    maps.loadRupture = table(loadRatios(:), stressByLoad, ruptureByLoad, lowerBand, upperBand, ...
        VariableNames=["loadRatio", "shellStress", "ruptureNominal", "ruptureLower", "ruptureUpper"]);

    maps.note = "Design maps are computed from the VERIFIED model. Absolute rupture and " + ...
        "coverage values inherit the unmeasured Weibull parameters, so the maps are " + ...
        "reliable for RANKING designs and for locating trends, not as performance guarantees.";
end
