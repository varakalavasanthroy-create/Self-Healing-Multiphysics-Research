function manifest = generateAllFigures(master, options)
%GENERATEALLFIGURES Render every figure the executed results actually support.
%   MANIFEST = GENERATEALLFIGURES(MASTER) writes the figure set to figures/ and
%   returns a manifest recording, for each figure, whether it was generated and
%   if not, why.
%
%   A figure is generated only when the data behind it exist. Where a comparison
%   has not been executed - Simulink, ANSYS, CFD, experiment - the figure is
%   still produced, but it shows the MATLAB result alongside an explicitly empty
%   comparison panel labelled NOT EXECUTED, so the absence is visible rather
%   than silently omitted. No figure ever displays an invented comparison curve.
    arguments
        master (1,1) struct
        options.OutputDir (1,1) string = fullfile(projectRoot(), "figures")
        options.Format (1,1) string = "png"
        options.Resolution (1,1) double = 200
        options.SaveFig (1,1) logical = true
    end
    if ~isfolder(options.OutputDir)
        mkdir(options.OutputDir);
    end
    cfg = master.config;
    logMessage("PHASE", "Figure generation");

    specs = figureSpecifications();
    name = strings(numel(specs), 1);
    generated = false(numel(specs), 1);
    reason = strings(numel(specs), 1);
    file = strings(numel(specs), 1);
    for i = 1:numel(specs)
        name(i) = specs(i).name;
        try
            figureHandle = specs(i).builder(master, cfg);
            if isempty(figureHandle)
                generated(i) = false;
                reason(i) = "data not available in this run";
                file(i) = "";
                continue
            end
            target = fullfile(options.OutputDir, specs(i).name + "." + options.Format);
            exportgraphics(figureHandle, target, Resolution=options.Resolution);
            if options.SaveFig
                savefig(figureHandle, fullfile(options.OutputDir, specs(i).name + ".fig"));
            end
            close(figureHandle);
            generated(i) = true;
            reason(i) = "generated from executed results";
            file(i) = string(target);
        catch err
            generated(i) = false;
            reason(i) = "ERROR: " + string(err.message);
            file(i) = "";
        end
    end
    manifest = table(name, generated, reason, file);
    logMessage("INFO", sprintf("%d of %d figures generated", sum(generated), numel(specs)));
    writetable(manifest, fullfile(options.OutputDir, "figure_manifest.csv"));
end

function specs = figureSpecifications()
%FIGURESPECIFICATIONS The figure set and the function that builds each one.
    names = ["01_geometry", "02_crack_field", "03_principal_stress", ...
        "04_hydrostatic_stress", "05_C2_angular_response", "06_three_region_stress", ...
        "07_finite_field_validity", "08_shell_failure_probability", ...
        "09_weibull_sensitivity", "10_encounter_probability", "11_release_fraction", ...
        "12_reservoir_volume", "13_transport_distance", "14_transport_velocity", ...
        "15_transport_pressure", "16_transport_sensitivity", "17_Re_Bo_Ca_Da", ...
        "18_population_distribution", "19_capsule_spacing", "20_MonteCarlo_convergence", ...
        "21_healing_coverage", "22_MATLAB_Simulink_comparison", ...
        "23_MATLAB_ANSYS_comparison", "24_analytical_ANSYS_comparison", ...
        "25_experimental_comparison", "26_uncertainty_propagation", "27_Sobol_indices", ...
        "28_Morris_screening", "29_design_map", "30_final_GOGATE", ...
        "31_validation_pyramid", "32_grid_convergence"];
    builders = {@figureGeometry, @figureCrackField, @figurePrincipalStress, ...
        @figureHydrostaticStress, @figureC2Angular, @figureThreeRegionStress, ...
        @figureFiniteFieldValidity, @figureShellFailure, @figureWeibullSensitivity, ...
        @figureEncounter, @figureReleaseFraction, @figureReservoirVolume, ...
        @figureTransportDistance, @figureTransportVelocity, @figureTransportPressure, ...
        @figureTransportSensitivity, @figureDimensionlessGroups, @figurePopulation, ...
        @figureSpacing, @figureMonteCarloConvergence, @figureHealingCoverage, ...
        @figureSimulinkComparison, @figureAnsysComparison, @figureAnalyticalAnsys, ...
        @figureExperimental, @figureUncertainty, @figureSobol, @figureMorris, ...
        @figureDesignMap, @figureGoGate, @figureValidationPyramid, @figureGridConvergence};
    specs = struct("name", num2cell(names), "builder", builders);
end

% --------------------------------------------------------------- figure builders
function f = figureGeometry(master, cfg)
    section = master.p2.section;
    f = newFigure("Capsule and crack geometry");
    tiledlayout(f, 1, 2, TileSpacing="compact", Padding="compact");
    ax = nexttile;
    hold(ax, "on");
    fill(ax, section.capsuleOuter.x*1e6, section.capsuleOuter.y*1e6, [0.85 0.90 0.98], ...
        EdgeColor=[0.2 0.3 0.6], LineWidth=1.2, DisplayName="PMMA shell");
    fill(ax, section.capsuleInner.x*1e6, section.capsuleInner.y*1e6, [0.98 0.90 0.80], ...
        EdgeColor=[0.7 0.4 0.1], LineWidth=1.0, DisplayName="healing-agent core");
    plot(ax, section.crackUpper.x*1e6, section.crackUpper.y*1e6, "k-", LineWidth=1.4, ...
        DisplayName="crack faces");
    plot(ax, section.crackLower.x*1e6, section.crackLower.y*1e6, "k-", LineWidth=1.4, ...
        HandleVisibility="off");
    plot(ax, 0, 0, "rp", MarkerSize=11, MarkerFaceColor="r", DisplayName="crack tip");
    axis(ax, "equal");
    xlim(ax, [-3 8]*cfg.capsuleDiameter*1e6);
    ylim(ax, [-3 3]*cfg.capsuleDiameter*1e6);
    xlabel(ax, "x (\mum)"); ylabel(ax, "y (\mum)");
    title(ax, "Section through crack and capsule");
    legend(ax, Location="northwest"); grid(ax, "on");

    ax2 = nexttile;
    crack = master.p2.crack;
    plot(ax2, crack.x*1e3, crack.w*1e6, LineWidth=1.6);
    hold(ax2, "on");
    xline(ax2, cfg.crackFrontStart*1e3, "--", "front start x_0", LabelVerticalAlignment="bottom");
    xlabel(ax2, "distance from crack tip (mm)");
    ylabel(ax2, "aperture w (\mum)");
    title(ax2, sprintf("Tapered aperture w = k\\surdx, global taper %.3f", crack.globalTaper));
    grid(ax2, "on");
end

function f = figureCrackField(master, cfg)
    sweep = master.p3.angularSweep;
    f = newFigure("Mode-I crack-tip field");
    ax = axes(f);
    p = master.p3.crackTip.p;
    plot(ax, rad2deg(sweep.theta), sweep.sigmaXX/p, LineWidth=1.5, DisplayName="\sigma_{xx}/p");
    hold(ax, "on");
    plot(ax, rad2deg(sweep.theta), sweep.sigmaYY/p, LineWidth=1.5, DisplayName="\sigma_{yy}/p");
    plot(ax, rad2deg(sweep.theta), sweep.sigmaXY/p, LineWidth=1.5, DisplayName="\sigma_{xy}/p");
    plot(ax, rad2deg(sweep.theta), sweep.sigmaZZ/p, LineWidth=1.5, DisplayName="\sigma_{zz}/p");
    plot(ax, rad2deg(sweep.theta), sweep.sigmaM/p, "k--", LineWidth=1.2, DisplayName="\sigma_m/p");
    xlabel(ax, "\theta (degrees)"); ylabel(ax, "stress / p");
    title(ax, sprintf("Williams field at d = %.0f \\mum, plane strain, \\nu = %.2f", ...
        cfg.crackTipDistance*1e6, cfg.matrixNu));
    legend(ax, Location="best"); grid(ax, "on"); xlim(ax, [-180 180]);
end

function f = figurePrincipalStress(master, cfg)
    shell = master.p4.crackTip;
    field = shell.field;
    f = newFigure("Shell maximum principal stress");
    ax = axes(f);
    contourf(ax, rad2deg(field.theta), field.radius/cfg.capsuleOuterRadius, ...
        field.maxPrincipal/1e6, 24, LineStyle="none");
    colormap(ax, parula); c = colorbar(ax); c.Label.String = "\sigma_1 (MPa)";
    hold(ax, "on");
    plot(ax, shell.peakThetaDeg, shell.peakRadiusOverOuter, "rp", MarkerSize=14, ...
        MarkerFaceColor="r");
    xlabel(ax, "\theta (degrees)"); ylabel(ax, "r / b");
    title(ax, sprintf("Peak \\sigma_1 = %.4f MPa at \\theta = %.1f deg, r/b = %.4f", ...
        shell.maxPrincipal/1e6, shell.peakThetaDeg, shell.peakRadiusOverOuter));
end

function f = figureHydrostaticStress(master, cfg)
    shell = master.p4.crackTip;
    field = shell.field;
    f = newFigure("Shell hydrostatic stress");
    ax = axes(f);
    contourf(ax, rad2deg(field.theta), field.radius/cfg.capsuleOuterRadius, ...
        field.hydrostatic/1e6, 24, LineStyle="none");
    c = colorbar(ax); c.Label.String = "\sigma_m (MPa)";
    xlabel(ax, "\theta (degrees)"); ylabel(ax, "r / b");
    title(ax, sprintf("Hydrostatic stress in the shell, core pressure %.3f MPa", ...
        shell.corePressure/1e6));
end

function f = figureC2Angular(master, ~)
    traction = master.p5.traction;
    f = newFigure("Outer surface traction");
    ax = axes(f);
    plot(ax, traction.thetaDeg, traction.normal/1e6, LineWidth=1.8, ...
        DisplayName="\sigma_{rr} from the field");
    hold(ax, "on");
    plot(ax, traction.thetaDeg, traction.normalReconstructed/1e6, "k--", LineWidth=1.2, ...
        DisplayName="C_0 + C_2 P_2(cos\theta)");
    plot(ax, traction.thetaDeg, traction.shear/1e6, LineWidth=1.5, ...
        DisplayName="\sigma_{r\theta}");
    xlabel(ax, "\theta (degrees)"); ylabel(ax, "traction (MPa)");
    title(ax, sprintf("C_0 = %.4f MPa, C_2 = %.4f MPa, reconstruction residual %.1e", ...
        traction.C0/1e6, traction.C2/1e6, traction.normalResidual));
    legend(ax, Location="best"); grid(ax, "on");
end

function f = figureThreeRegionStress(master, cfg)
    shell = master.p4.crackTip;
    field = shell.field;
    [~, iEquator] = min(abs(shell.theta - pi/2));
    [~, iPole] = min(abs(shell.theta - 0));
    f = newFigure("Three-region radial stress profiles");
    ax = axes(f);
    radius = shell.radius/cfg.capsuleOuterRadius;
    plot(ax, radius, field.sigmaRR(:, iPole)/1e6, LineWidth=1.6, DisplayName="\sigma_{rr} at \theta = 0");
    hold(ax, "on");
    plot(ax, radius, field.sigmaTT(:, iPole)/1e6, LineWidth=1.6, DisplayName="\sigma_{\theta\theta} at \theta = 0");
    plot(ax, radius, field.sigmaRR(:, iEquator)/1e6, "--", LineWidth=1.6, DisplayName="\sigma_{rr} at \theta = 90");
    plot(ax, radius, field.sigmaTT(:, iEquator)/1e6, "--", LineWidth=1.6, DisplayName="\sigma_{\theta\theta} at \theta = 90");
    xlabel(ax, "r / b"); ylabel(ax, "stress (MPa)");
    title(ax, "Exact three-region shell stress: no \chi interpolation, no G_{eff}");
    legend(ax, Location="best"); grid(ax, "on");
end

function f = figureFiniteFieldValidity(master, ~)
    validity = master.p3.validity;
    f = newFigure("Asymptotic field admissibility");
    ax = axes(f);
    labels = validity.conditions;
    values = double(validity.satisfied);
    b = bar(ax, values, FaceColor="flat");
    b.CData(values == 1, :) = repmat([0.2 0.6 0.3], sum(values == 1), 1);
    b.CData(values == 0, :) = repmat([0.8 0.3 0.2], sum(values == 0), 1);
    ax.XTickLabel = labels; ax.XTickLabelRotation = 20;
    ylim(ax, [0 1.3]); ylabel(ax, "satisfied");
    title(ax, "Conditions for using the asymptotic field as the capsule far field");
    grid(ax, "on");
end

function f = figureShellFailure(master, cfg)
    stress = linspace(0, 1.2*cfg.shellSigma0Range(2), 400);
    f = newFigure("Shell failure probability");
    ax = axes(f);
    hold(ax, "on");
    for m = [cfg.shellWeibullMRange(1), cfg.shellWeibullMNominal, cfg.shellWeibullMRange(2)]
        plot(ax, stress/1e6, weibullFailure(stress, cfg.shellSigma0Nominal, m), ...
            LineWidth=1.6, DisplayName=sprintf("m = %.1f", m));
    end
    applied = master.p5.shell.maxPrincipal;
    xline(ax, applied/1e6, "k--", sprintf("applied %.2f MPa", applied/1e6));
    xlabel(ax, "maximum principal stress (MPa)"); ylabel(ax, "P_f");
    title(ax, "Weibull failure probability at \sigma_0 = " + string(cfg.shellSigma0Nominal/1e6) + " MPa");
    legend(ax, Location="southeast"); grid(ax, "on");
end

function f = figureWeibullSensitivity(master, ~)
    grid1 = master.p5.weibullGrid;
    f = newFigure("Weibull sensitivity");
    ax = axes(f);
    data = table2array(grid1(:, 2:end));
    h = heatmap(f, string(master.p5.weibullModuli), string(grid1.sigma0MPa), log10(max(data, 1e-16)));
    h.Title = "log_{10} P_f at the applied shell stress";
    h.XLabel = "Weibull modulus m"; h.YLabel = "\sigma_0 (MPa)";
    delete(ax);
end

function f = figureEncounter(master, ~)
    data = master.p5.encounterProbability;
    f = newFigure("Encounter probability");
    ax = axes(f);
    plot(ax, data.activationOverD, data.analytic, "-o", LineWidth=1.6, DisplayName="exact geometry 2 r_a n_v");
    hold(ax, "on");
    plot(ax, data.activationOverD, data.monteCarlo, "s--", LineWidth=1.4, DisplayName="Monte Carlo");
    xlabel(ax, "activation radius / D"); ylabel(ax, "activated capsules per m^2");
    title(ax, sprintf("Encounter estimator validated against exact geometry (worst %.2f%%)", ...
        max(data.relativeError)*100));
    legend(ax, Location="northwest"); grid(ax, "on");
end

function f = figureReleaseFraction(master, cfg)
    aperture = linspace(0, 2*cfg.capsuleDiameter, 400);
    f = newFigure("Release fraction");
    ax = axes(f);
    plot(ax, aperture/cfg.capsuleDiameter, releaseFraction(aperture, cfg.capsuleDiameter), ...
        LineWidth=1.8);
    hold(ax, "on");
    operating = master.p6.releaseFraction;
    xline(ax, master.p5.apertureAtFront/cfg.capsuleDiameter, "k--", ...
        sprintf("operating point, \\eta = %.4f", operating));
    xlabel(ax, "crack aperture / D"); ylabel(ax, "evacuated fraction \eta");
    title(ax, "Progressive release: rupture is not instantaneous complete evacuation");
    grid(ax, "on");
end

function f = figureReservoirVolume(master, ~)
    ledger = master.p6.ledger;
    position = master.p6.position;
    transport = master.p6.transport;
    released = transport.volumeOfLength(position);
    remaining = transport.coreVolume - released;
    f = newFigure("Reservoir depletion");
    ax = axes(f);
    plot(ax, master.p6.time*1e3, released*1e18, LineWidth=1.8, DisplayName="released");
    hold(ax, "on");
    plot(ax, master.p6.time*1e3, remaining*1e18, LineWidth=1.8, DisplayName="remaining");
    yline(ax, transport.coreVolume*1e18, "k--", "capsule reservoir");
    xlabel(ax, "time (ms)"); ylabel(ax, "volume (\mum^3)");
    title(ax, sprintf("Finite reservoir: mass residual %.1e, stop = %s", ...
        abs(ledger.residual), ledger.stopReason));
    legend(ax, Location="east"); grid(ax, "on");
end

function f = figureTransportDistance(master, cfg)
    f = newFigure("Transport distance");
    ax = axes(f);
    fill = (master.p6.position - cfg.crackFrontStart)/cfg.capsuleDiameter;
    plot(ax, master.p6.time*1e3, fill, LineWidth=1.8);
    xlabel(ax, "time (ms)"); ylabel(ax, "fill length / D");
    title(ax, sprintf("Fill length %.4f \\mum = %.4f D, reached in %.4f ms", ...
        master.p6.ledger.fillLength*1e6, master.p6.ledger.fillLength/cfg.capsuleDiameter, ...
        master.p6.ledger.finalTime*1e3));
    grid(ax, "on");
end

function f = figureTransportVelocity(master, ~)
    f = newFigure("Front velocity");
    ax = axes(f);
    semilogy(ax, master.p6.position*1e6, max(master.p6.frontVelocity, 1e-12), LineWidth=1.6);
    xlabel(ax, "front position (\mum)"); ylabel(ax, "front speed (m/s)");
    title(ax, "Front speed falls as the filled region lengthens and resistance accumulates");
    grid(ax, "on");
end

function f = figureTransportPressure(master, ~)
    f = newFigure("Capillary pressure and flow rate");
    ax = axes(f);
    yyaxis(ax, "left");
    plot(ax, master.p6.position*1e6, master.p6.capillaryPressure/1e3, LineWidth=1.6);
    ylabel(ax, "capillary pressure (kPa)");
    yyaxis(ax, "right");
    semilogy(ax, master.p6.position*1e6, max(master.p6.flowRate, 1e-24), LineWidth=1.6);
    ylabel(ax, "flow rate (m^3/s)");
    xlabel(ax, "front position (\mum)");
    title(ax, "Driving pressure and volumetric flow along the tapered crack");
    grid(ax, "on");
end

function f = figureTransportSensitivity(master, ~)
    sweep = master.p6.sensitivity;
    f = newFigure("Transport sensitivity");
    tiledlayout(f, 1, 2, TileSpacing="compact", Padding="compact");
    ax1 = nexttile;
    parameters = unique(sweep.parameterName, "stable");
    hold(ax1, "on");
    for i = 1:numel(parameters)
        mask = sweep.parameterName == parameters(i);
        plot(ax1, sweep.factor(mask), sweep.transportTime(mask)*1e3, "-o", ...
            LineWidth=1.4, DisplayName=parameters(i));
    end
    set(ax1, YScale="log");
    xlabel(ax1, "factor or angle"); ylabel(ax1, "transport time (ms)");
    title(ax1, "RATE responds to viscosity and surface tension");
    legend(ax1, Location="best", Interpreter="none"); grid(ax1, "on");

    ax2 = nexttile;
    hold(ax2, "on");
    for i = 1:numel(parameters)
        mask = sweep.parameterName == parameters(i);
        plot(ax2, sweep.factor(mask), sweep.fillOverD(mask), "-o", LineWidth=1.4, ...
            DisplayName=parameters(i));
    end
    xlabel(ax2, "factor or angle"); ylabel(ax2, "fill length / D");
    title(ax2, "EXTENT responds only to the reservoir and the aperture");
    grid(ax2, "on");
end

function f = figureDimensionlessGroups(master, ~)
    groups = master.p6.groups;
    names = ["Re", "Bo", "Ca", "Da"];
    values = [groups.reynolds, groups.bond, groups.capillary, groups.damkohler];
    f = newFigure("Dimensionless groups");
    ax = axes(f);
    bar(ax, values);
    set(ax, YScale="log", XTickLabel=names);
    ylabel(ax, "value");
    yline(ax, 1, "k--", "unity");
    title(ax, sprintf("%s; %s", groups.extentControl, groups.rateControl));
    grid(ax, "on");
end

function f = figurePopulation(master, ~)
    chain = master.p7.chain;
    f = newFigure("Capsule population");
    tiledlayout(f, 1, 2, TileSpacing="compact", Padding="compact");
    ax1 = nexttile;
    histogram(ax1, chain.diameter*1e6, 80, Normalization="pdf");
    xlabel(ax1, "capsule diameter (\mum)"); ylabel(ax1, "probability density");
    title(ax1, sprintf("p(D): mean %.3f \\mum, CV %.4f", ...
        master.p7.statistics.diameterMean*1e6, master.p7.statistics.diameterCv));
    grid(ax1, "on");
    ax2 = nexttile;
    idx = 1:max(1, floor(numel(chain.diameter)/4000)):numel(chain.diameter);
    scatter(ax2, chain.diameter(idx)*1e6, chain.thickness(idx)*1e6, 6, "filled", ...
        MarkerFaceAlpha=0.25);
    xlabel(ax2, "diameter (\mum)"); ylabel(ax2, "shell thickness (\mum)");
    title(ax2, sprintf("p(t|D): correlation %.4f (USER-SUPPLIED, not calibrated)", ...
        master.p7.statistics.sampleCorrelation));
    grid(ax2, "on");
end

function f = figureSpacing(master, ~)
    f = newFigure("Capsule spacing and clustering");
    tiledlayout(f, 1, 2, TileSpacing="compact", Padding="compact");
    ax1 = nexttile;
    plot(ax1, master.p7.pairCorrelationPoisson.r*1e6, master.p7.pairCorrelationPoisson.g, ...
        "-o", LineWidth=1.4, DisplayName="Poisson");
    hold(ax1, "on");
    plot(ax1, master.p7.pairCorrelationHardCore.r*1e6, master.p7.pairCorrelationHardCore.g, ...
        "-s", LineWidth=1.4, DisplayName="hard core");
    yline(ax1, 1, "k--", "ideal gas");
    xlabel(ax1, "separation r (\mum)"); ylabel(ax1, "g(r)");
    title(ax1, "Pair correlation, minimum-image convention");
    legend(ax1, Location="southeast"); grid(ax1, "on");
    ax2 = nexttile;
    histogram(ax2, master.p7.nearestNeighbourPoisson*1e6, 25, Normalization="pdf", ...
        DisplayName="Poisson", FaceAlpha=0.5);
    hold(ax2, "on");
    histogram(ax2, master.p7.nearestNeighbourHardCore*1e6, 25, Normalization="pdf", ...
        DisplayName="hard core", FaceAlpha=0.5);
    xlabel(ax2, "nearest-neighbour distance (\mum)"); ylabel(ax2, "density");
    title(ax2, "Clustering control changes the spacing statistics");
    legend(ax2, Location="northeast"); grid(ax2, "on");
end

function f = figureMonteCarloConvergence(master, ~)
    convergence = master.p7.convergence;
    f = newFigure("Monte Carlo convergence");
    ax = axes(f);
    errorbar(ax, convergence.sampleCount, convergence.meanDiameter*1e6, ...
        convergence.ci95HalfWidth*1e6, "-o", LineWidth=1.5);
    set(ax, XScale="log");
    xlabel(ax, "sample count N"); ylabel(ax, "mean diameter (\mum)");
    title(ax, sprintf("Convergence with 95%% confidence intervals, demonstrated to N = %g", ...
        convergence.Properties.UserData.highestLevel));
    grid(ax, "on");
end

function f = figureHealingCoverage(master, cfg) %#ok<INUSD>
    maps = master.p10.maps.densityCoverage;
    f = newFigure("Healing coverage");
    ax = axes(f);
    yyaxis(ax, "left");
    semilogx(ax, maps.numberDensity, maps.coverage, LineWidth=1.8);
    ylabel(ax, "healing coverage fraction");
    yyaxis(ax, "right");
    semilogx(ax, maps.numberDensity, maps.volumeFraction, LineWidth=1.8);
    ylabel(ax, "capsule volume fraction");
    xlabel(ax, "capsule number density (1/m^3)");
    title(ax, "Coverage against the volume fraction it costs (UPPER BOUND: filled is not healed)");
    grid(ax, "on");
end

function f = figureSimulinkComparison(master, ~)
    comparison = master.p9.simulinkComparison;
    if comparison.status == "NOT_EXECUTED"
        f = notExecutedFigure("MATLAB versus Simulink", comparison.reason, ...
            "SIMULINK_STATUS = NOT_EXECUTED", comparison.table);
    else
        f = newFigure("MATLAB versus Simulink numerical benchmark");
        ax = axes(f); bar(ax, comparison.table.relativeError);
        xticks(ax, 1:height(comparison.table)); xticklabels(ax, comparison.table.quantity);
        xtickangle(ax, 30); ylabel(ax, "relative error");
        title(ax, "Executed numerical benchmark; physical coupling verification is separate");
    end
end

function f = figureAnsysComparison(master, ~)
    f = notExecutedFigure("MATLAB versus ANSYS", master.p9.ansys.reason, ...
        "ANSYS deck exported, no solution available", table());
end

function f = figureAnalyticalAnsys(master, ~)
    f = notExecutedFigure("Analytical versus ANSYS", master.p9.ansys.reason, ...
        "Awaiting an independent ANSYS solution", table());
end

function f = figureExperimental(master, ~)
    plan = master.p9.experimentalPlan;
    f = newFigure("Experimental validation");
    ax = axes(f);
    axis(ax, "off");
    text(ax, 0.02, 0.96, "EXPERIMENTAL STATUS: NOT AVAILABLE", FontWeight="bold", ...
        FontSize=13, VerticalAlignment="top");
    text(ax, 0.02, 0.88, "No experimental data exist for this system. The planned programme:", ...
        FontSize=10, VerticalAlignment="top");
    lines = compose("%s.  %s  ->  closes %s", plan.priority, plan.experiment, plan.closesGap);
    text(ax, 0.02, 0.80, strjoin(lines, newline), FontSize=9, VerticalAlignment="top", ...
        Interpreter="none");
    title(ax, "Experimental validation plan");
end

function f = figureUncertainty(master, ~)
    responses = master.p10.uq.responses;
    names = master.p10.uq.responseNames;
    f = newFigure("Uncertainty propagation");
    tiledlayout(f, 1, numel(names), TileSpacing="compact", Padding="compact");
    for i = 1:numel(names)
        ax = nexttile;
        histogram(ax, responses(:, i), 50, Normalization="pdf");
        xlabel(ax, names(i), Interpreter="none"); ylabel(ax, "density");
        title(ax, sprintf("p05 %.3g, p95 %.3g", prctile(responses(:, i), 5), ...
            prctile(responses(:, i), 95)));
        grid(ax, "on");
    end
end

function f = figureSobol(master, ~)
    sobol = master.p10.sobol;
    f = newFigure("Sobol indices");
    ax = axes(f);
    bar(ax, [sobol.firstOrder, sobol.totalOrder]);
    ax.XTickLabel = sobol.parameter; ax.XTickLabelRotation = 25;
    ylabel(ax, "Sobol index");
    legend(ax, ["first order", "total order"], Location="northeast");
    title(ax, sprintf("Variance decomposition of rupture probability; first-order sum %.3f", ...
        sum(sobol.firstOrder)));
    grid(ax, "on");
end

function f = figureMorris(master, ~)
    morris = master.p10.morris;
    transport = master.p10.morrisTransport;
    f = newFigure("Morris screening");
    ax = axes(f);
    scatter(ax, morris.muStar, morris.sigma, 60, "filled", DisplayName="rupture response");
    hold(ax, "on");
    scatter(ax, transport.muStar, transport.sigma, 60, "s", DisplayName="transport response");
    text(ax, morris.muStar, morris.sigma, "  " + morris.parameter, FontSize=8, Interpreter="none");
    xlabel(ax, "\mu^* (influence)"); ylabel(ax, "\sigma (interaction or nonlinearity)");
    title(ax, "Morris screening on both responses: a parameter is only fixed when inert for both");
    legend(ax, Location="northwest"); grid(ax, "on");
end

function f = figureDesignMap(master, ~)
    maps = master.p10.maps;
    f = newFigure("Design maps");
    tiledlayout(f, 1, 2, TileSpacing="compact", Padding="compact");
    ax1 = nexttile;
    contourf(ax1, maps.diameterSpacing.diameter*1e6, maps.diameterSpacing.spacing*1e6, ...
        maps.diameterSpacing.coverage', 20, LineStyle="none");
    c = colorbar(ax1); c.Label.String = "coverage";
    xlabel(ax1, "capsule diameter (\mum)"); ylabel(ax1, "mean spacing (\mum)");
    title(ax1, "Diameter against spacing");
    ax2 = nexttile;
    plot(ax2, maps.thicknessRupture.thickness*1e6, maps.thicknessRupture.ruptureProbability, ...
        LineWidth=1.8);
    xlabel(ax2, "shell thickness (\mum)"); ylabel(ax2, "rupture probability");
    title(ax2, "Thicker shell, lower stress, lower rupture probability");
    grid(ax2, "on");
end

function f = figureGoGate(master, ~)
    final = master.final;
    f = newFigure("Final GO gate");
    ax = axes(f);
    axis(ax, "off");
    statusColour = containers.Map(["GREEN", "AMBER", "RED", "NOT EXECUTED", "NOT AVAILABLE"], ...
        {[0.2 0.6 0.3], [0.9 0.7 0.2], [0.8 0.25 0.2], [0.55 0.55 0.6], [0.4 0.4 0.45]});
    for i = 1:height(final.table)
        y = 1 - i*0.105;
        colour = statusColour(final.table.status(i));
        % Blend the status colour towards white for the fill, so the label text
        % stays legible on top of it. A saturated fill hides the label.
        tint = 1 - 0.72*(1 - colour);
        rectangle(ax, Position=[0.02, y - 0.042, 0.96, 0.085], FaceColor=tint, ...
            EdgeColor=colour, LineWidth=1.4, Curvature=0.15);
        text(ax, 0.05, y, sprintf("%s  %s", final.table.gateId(i), final.table.gateName(i)), ...
            FontWeight="bold", FontSize=10, Color=[0.12 0.12 0.15], VerticalAlignment="middle");
        text(ax, 0.68, y, final.table.status(i), FontSize=10, Color=0.55*colour, ...
            FontWeight="bold", VerticalAlignment="middle");
    end
    xlim(ax, [0 1]); ylim(ax, [0 1]);
    title(ax, "Final GO gate: computational and experimental status reported separately");
end

function f = figureValidationPyramid(master, ~)
    hierarchy = master.p9.validationHierarchy;
    f = newFigure("Validation pyramid");
    ax = axes(f);
    axis(ax, "off");
    levels = flipud(hierarchy.level);
    statuses = flipud(hierarchy.status);
    colours = containers.Map(["GREEN", "NOT EXECUTED", "NOT AVAILABLE"], ...
        {[0.2 0.6 0.3], [0.55 0.55 0.6], [0.4 0.4 0.45]});
    n = numel(levels);
    for i = 1:n
        width = 0.25 + 0.65*(i - 1)/(n - 1);
        y = 0.08 + (i - 1)*0.145;
        colour = colours(statuses(i));
        tint = 1 - 0.72*(1 - colour);
        rectangle(ax, Position=[0.5 - width/2, y, width, 0.11], ...
            FaceColor=tint, EdgeColor=colour, LineWidth=1.4);
        text(ax, 0.5, y + 0.055, sprintf("%s  -  %s", levels(i), statuses(i)), ...
            HorizontalAlignment="center", FontSize=10, FontWeight="bold", ...
            Color=[0.12 0.12 0.15]);
    end
    xlim(ax, [0 1]); ylim(ax, [0 1]);
    title(ax, "A higher level is never claimed on the strength of a lower one");
end

function f = figureGridConvergence(master, ~)
    f = newFigure("Convergence studies");
    tiledlayout(f, 1, 2, TileSpacing="compact", Padding="compact");
    ax1 = nexttile;
    loglog(ax1, master.p9.transportGrid.steps, master.p9.transportGrid.relativeError, "-o", ...
        LineWidth=1.6);
    xlabel(ax1, "marching steps"); ylabel(ax1, "relative error against the closed form");
    title(ax1, "Transport integrator convergence");
    grid(ax1, "on");
    ax2 = nexttile;
    semilogx(ax2, master.p9.shellGrid.pointCount, master.p9.shellGrid.peakStress/1e6, "-o", ...
        LineWidth=1.6);
    xlabel(ax2, "grid points"); ylabel(ax2, "peak \sigma_1 (MPa)");
    title(ax2, "Peak-search grid refinement (sampling error, not solution error)");
    grid(ax2, "on");
end

% ------------------------------------------------------------------- helpers
function f = newFigure(titleText)
%NEWFIGURE Create an invisible, light-themed figure of consistent size.
%   The light theme is forced explicitly. MATLAB R2025a follows the desktop
%   theme by default, so a figure exported from a dark-themed session comes out
%   with black axes and grey text, which is unusable in a report.
    f = figure(Visible="off", Position=[100, 100, 1100, 520], Color="w", Name=titleText);
    applyLightTheme(f);
end

function applyLightTheme(f)
%APPLYLIGHTTHEME Force a light figure theme where the release supports it.
    try
        f.Theme = "light";
    catch
        % Releases before R2025a have no figure theme; the default is light.
    end
end

function f = notExecutedFigure(titleText, reasonText, bannerText, contentTable)
%NOTEXECUTEDFIGURE Render a comparison that has not been executed, visibly.
    f = newFigure(titleText);
    ax = axes(f);
    axis(ax, "off");
    rectangle(ax, Position=[0.03, 0.62, 0.94, 0.3], FaceColor=[0.92 0.92 0.94], ...
        EdgeColor=[0.45 0.45 0.5], LineWidth=1.5, Curvature=0.08);
    text(ax, 0.5, 0.82, bannerText, HorizontalAlignment="center", FontSize=15, ...
        FontWeight="bold", Color=[0.3 0.3 0.35]);
    text(ax, 0.5, 0.70, reasonText, HorizontalAlignment="center", FontSize=10, ...
        Color=[0.3 0.3 0.35]);
    text(ax, 0.03, 0.52, "No comparison curve is drawn, because no independent result exists.", ...
        FontSize=10, FontAngle="italic");
    if ~isempty(contentTable) && height(contentTable) > 0
        lines = compose("%s: MATLAB value available, independent value NOT EXECUTED", ...
            string(contentTable{:, 1}));
        text(ax, 0.03, 0.44, strjoin(lines, newline), FontSize=9, VerticalAlignment="top", ...
            Interpreter="none");
    end
    xlim(ax, [0 1]); ylim(ax, [0 1]);
    title(ax, titleText);
end
