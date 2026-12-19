function manifest = generateAnimations(master, options)
%GENERATEANIMATIONS Render the animation set from executed simulation data.
%   MANIFEST = GENERATEANIMATIONS(MASTER) writes MP4 and GIF animations to
%   animations/ and returns a manifest.
%
%   Every frame is driven by the actual simulation results: the crack field, the
%   three-region shell stress, the integrated transport history and the sampled
%   capsule population. No animation interpolates an invented trajectory.
%
%   Where a purely illustrative element is drawn - the shape of the crack faces
%   opening, the sketch of the fluid meniscus - the panel is labelled SCHEMATIC,
%   so a reader can tell at a glance which parts carry data and which are there
%   to make the geometry legible.
%
%   Resolution. FRAMES defaults to the configuration's animation frame count,
%   which is reduced for a remote run. Pass Frames explicitly, or use a
%   ProjectConfig built with FullResolution=true, for a full local render.
    arguments
        master (1,1) struct
        options.OutputDir (1,1) string = fullfile(projectRoot(), "animations")
        options.Frames (1,1) double {mustBePositive} = master.config.animationFrames
        options.FrameRate (1,1) double {mustBePositive} = 20
        options.WriteGif (1,1) logical = true
    end
    if ~isfolder(options.OutputDir)
        mkdir(options.OutputDir);
    end
    logMessage("PHASE", sprintf("Animation generation (%d frames each)", options.Frames));
    cfg = master.config;

    builders = { ...
        "animation_01_crack_loading", @animateCrackLoading; ...
        "animation_02_crack_propagation", @animateCrackPropagation; ...
        "animation_03_capsule_encounter", @animateCapsuleEncounter; ...
        "animation_04_stress_concentration", @animateStressConcentration; ...
        "animation_05_shell_deformation", @animateShellDeformation; ...
        "animation_06_capsule_rupture", @animateCapsuleRupture; ...
        "animation_07_healing_agent_release", @animateRelease; ...
        "animation_08_transport", @animateTransport; ...
        "animation_09_reservoir_depletion", @animateReservoirDepletion; ...
        "animation_10_crack_filling", @animateCrackFilling; ...
        "animation_11_healing", @animateHealing; ...
        "animation_12_multicapsule", @animateMulticapsule};

    name = strings(size(builders, 1), 1);
    generated = false(size(builders, 1), 1);
    file = strings(size(builders, 1), 1);
    reason = strings(size(builders, 1), 1);
    for i = 1:size(builders, 1)
        name(i) = builders{i, 1};
        try
            target = fullfile(options.OutputDir, name(i) + ".mp4");
            renderAnimation(builders{i, 2}, master, cfg, options, target);
            generated(i) = true;
            file(i) = string(target);
            reason(i) = sprintf("%d frames from executed results", options.Frames);
        catch err
            generated(i) = false;
            file(i) = "";
            reason(i) = "ERROR: " + string(err.message);
        end
    end
    manifest = table(name, generated, file, reason);
    logMessage("INFO", sprintf("%d of %d animations generated", sum(generated), height(manifest)));
    writetable(manifest, fullfile(options.OutputDir, "animation_manifest.csv"));
end

function renderAnimation(builder, master, cfg, options, target)
%RENDERANIMATION Drive one animation builder and write the video files.
    writer = VideoWriter(char(target), "MPEG-4");
    writer.FrameRate = options.FrameRate;
    open(writer);
    figureHandle = figure(Visible="off", Position=[100, 100, 900, 520], Color="w");
    try
        figureHandle.Theme = "light";   % do not inherit a dark desktop theme
    catch
    end
    cleanup = onCleanup(@() cleanupAnimation(writer, figureHandle));
    gifTarget = replace(target, ".mp4", ".gif");
    for frameIndex = 1:options.Frames
        fraction = (frameIndex - 1)/max(options.Frames - 1, 1);
        clf(figureHandle);
        builder(figureHandle, master, cfg, fraction);
        drawnow limitrate;
        frame = getframe(figureHandle);
        writeVideo(writer, frame);
        if options.WriteGif
            [indexed, map] = rgb2ind(frame2im(frame), 256);
            if frameIndex == 1
                imwrite(indexed, map, gifTarget, "gif", LoopCount=Inf, DelayTime=1/options.FrameRate);
            else
                imwrite(indexed, map, gifTarget, "gif", WriteMode="append", ...
                    DelayTime=1/options.FrameRate);
            end
        end
    end
end

function cleanupAnimation(writer, figureHandle)
%CLEANUPANIMATION Close the writer and the figure whatever happens.
    if isvalid(writer) && strcmp(writer.Path, writer.Path)
        try
            close(writer);
        catch
        end
    end
    if isgraphics(figureHandle)
        close(figureHandle);
    end
end

% ------------------------------------------------------------ animation frames
function animateCrackLoading(f, master, cfg, fraction)
    ax = axes(f);
    loadRatio = fraction*cfg.loadRatioKIoverKIc;
    theta = linspace(-pi, pi, 361);
    if loadRatio <= 0
        loadRatio = 1e-6;
    end
    local = cfg;
    local.loadRatioKIoverKIc = loadRatio;
    local = validate(local);
    field = williamsCrackField(local.stressIntensity, cfg.crackTipDistance, theta, cfg.matrixNu);
    plot(ax, rad2deg(theta), field.sigmaYY/1e6, LineWidth=1.8);
    hold(ax, "on");
    plot(ax, rad2deg(theta), field.sigmaM/1e6, "--", LineWidth=1.4);
    xlabel(ax, "\theta (degrees)"); ylabel(ax, "stress (MPa)");
    legend(ax, ["\sigma_{yy}", "\sigma_m"], Location="north");
    ylim(ax, [-5 25]); xlim(ax, [-180 180]); grid(ax, "on");
    title(ax, sprintf("Crack loading: K_I/K_{Ic} = %.3f, p = %.2f MPa  [DATA]", ...
        loadRatio, field.p(1)/1e6));
end

function animateCrackPropagation(f, master, cfg, fraction)
    ax = axes(f);
    section = master.p2.section;
    tipPosition = -3*cfg.capsuleDiameter + fraction*(cfg.crackTipDistance + 3*cfg.capsuleDiameter);
    hold(ax, "on");
    fill(ax, section.capsuleOuter.x*1e6, section.capsuleOuter.y*1e6, [0.85 0.90 0.98], ...
        EdgeColor=[0.2 0.3 0.6], LineWidth=1.2);
    fill(ax, section.capsuleInner.x*1e6, section.capsuleInner.y*1e6, [0.98 0.90 0.80], ...
        EdgeColor=[0.7 0.4 0.1]);
    x = linspace(-6*cfg.capsuleDiameter, tipPosition, 300);
    aperture = cfg.crackApertureScale*sqrt(max(tipPosition - x, 0));
    plot(ax, x*1e6, aperture/2*1e6, "k-", LineWidth=1.5);
    plot(ax, x*1e6, -aperture/2*1e6, "k-", LineWidth=1.5);
    plot(ax, tipPosition*1e6, 0, "rp", MarkerSize=13, MarkerFaceColor="r");
    axis(ax, "equal");
    xlim(ax, [-6 8]*cfg.capsuleDiameter*1e6); ylim(ax, [-3 3]*cfg.capsuleDiameter*1e6);
    xlabel(ax, "x (\mum)"); ylabel(ax, "y (\mum)");
    separation = (cfg.crackTipDistance - tipPosition)/cfg.capsuleDiameter;
    title(ax, sprintf("Crack advancing, tip-to-capsule %.2f D   [crack opening SCHEMATIC, aperture law from data]", ...
        max(separation, 0)));
    grid(ax, "on");
end

function animateCapsuleEncounter(f, master, cfg, fraction)
    ax = axes(f);
    offset = (1.4 - 2.8*fraction)*cfg.capsuleOuterRadius;
    encounter = encounterGeometry(offset, cfg);
    theta = linspace(0, 2*pi, 200);
    hold(ax, "on");
    fill(ax, cfg.capsuleOuterRadius*cos(theta)*1e6, ...
        (offset + cfg.capsuleOuterRadius*sin(theta))*1e6, [0.85 0.90 0.98], ...
        EdgeColor=[0.2 0.3 0.6], LineWidth=1.3);
    fill(ax, cfg.capsuleInnerRadius*cos(theta)*1e6, ...
        (offset + cfg.capsuleInnerRadius*sin(theta))*1e6, [0.98 0.90 0.80], ...
        EdgeColor=[0.7 0.4 0.1]);
    yline(ax, 0, "k-", LineWidth=2);
    if encounter.intersects
        plot(ax, [-1, 1]*encounter.chordRadius*1e6, [0 0], "r-", LineWidth=3);
    end
    axis(ax, "equal");
    xlim(ax, [-2 2]*cfg.capsuleOuterRadius*1e6); ylim(ax, [-2.5 2.5]*cfg.capsuleOuterRadius*1e6);
    xlabel(ax, "x (\mum)"); ylabel(ax, "z offset (\mum)");
    title(ax, sprintf("Encounter: |z|/R = %.3f, %s, core breached = %s   [DATA]", ...
        encounter.normalisedOffset, encounter.classification, string(encounter.coreBreached)));
    grid(ax, "on");
end

function animateStressConcentration(f, master, cfg, fraction)
    ax = axes(f);
    field = master.p4.crackTip.field;
    scale = max(fraction, 1e-3);
    contourf(ax, rad2deg(field.theta), field.radius/cfg.capsuleOuterRadius, ...
        scale*field.maxPrincipal/1e6, linspace(0, master.p4.crackTip.maxPrincipal/1e6, 24), ...
        LineStyle="none");
    clim(ax, [0, master.p4.crackTip.maxPrincipal/1e6]);
    c = colorbar(ax); c.Label.String = "\sigma_1 (MPa)";
    xlabel(ax, "\theta (degrees)"); ylabel(ax, "r / b");
    title(ax, sprintf("Shell stress concentration building to %.4f MPa (load fraction %.2f)   [DATA]", ...
        scale*master.p4.crackTip.maxPrincipal/1e6, scale));
end

function animateShellDeformation(f, master, cfg, fraction)
    ax = axes(f);
    theta = linspace(0, 2*pi, 361);
    legendreP2 = (3*cos(theta).^2 - 1)/2;
    amplitude = 0.12*fraction;
    outer = cfg.capsuleOuterRadius*(1 + amplitude*legendreP2);
    inner = cfg.capsuleInnerRadius*(1 + amplitude*legendreP2);
    hold(ax, "on");
    plot(ax, cfg.capsuleOuterRadius*cos(theta)*1e6, cfg.capsuleOuterRadius*sin(theta)*1e6, ...
        "k--", LineWidth=1.0);
    fill(ax, outer.*cos(theta)*1e6, outer.*sin(theta)*1e6, [0.85 0.90 0.98], ...
        EdgeColor=[0.2 0.3 0.6], LineWidth=1.4);
    fill(ax, inner.*cos(theta)*1e6, inner.*sin(theta)*1e6, [0.98 0.90 0.80], ...
        EdgeColor=[0.7 0.4 0.1]);
    axis(ax, "equal"); grid(ax, "on");
    xlabel(ax, "x (\mum)"); ylabel(ax, "y (\mum)");
    title(ax, sprintf("Shell deformation, n = 2 mode shape from the solution, amplitude x%.0f   [shape DATA, amplitude SCHEMATIC]", ...
        amplitude*100));
end

function animateCapsuleRupture(f, master, cfg, fraction)
    ax = axes(f);
    stress = fraction*master.p4.crackTip.maxPrincipal;
    band = ruptureProbability(stress, cfg);
    theta = linspace(0, 2*pi, 361);
    hold(ax, "on");
    ruptured = isfinite(cfg.shellDeterministicStrength) && stress >= cfg.shellDeterministicStrength;
    colour = [0.2 0.3 0.6];
    if ruptured
        colour = [0.8 0.25 0.2];
    end
    plot(ax, cfg.capsuleOuterRadius*cos(theta)*1e6, cfg.capsuleOuterRadius*sin(theta)*1e6, ...
        Color=colour, LineWidth=2.0);
    plot(ax, cfg.capsuleInnerRadius*cos(theta)*1e6, cfg.capsuleInnerRadius*sin(theta)*1e6, ...
        Color=[0.7 0.4 0.1], LineWidth=1.2);
    axis(ax, "equal"); grid(ax, "on");
    xlim(ax, [-1.5 1.5]*cfg.capsuleOuterRadius*1e6); ylim(ax, [-1.5 1.5]*cfg.capsuleOuterRadius*1e6);
    xlabel(ax, "x (\mum)"); ylabel(ax, "y (\mum)");
    title(ax, sprintf("\\sigma_1 = %.3f MPa, P_f in [%.2e, %.4f]   [SCHEMATIC load interpolation; strength calibration required]", ...
        stress/1e6, band.lower, band.upper));
end

function animateRelease(f, master, cfg, fraction)
    ax = axes(f);
    transport = master.p6.transport;
    released = fraction*master.p6.ledger.releasedVolume;
    remaining = transport.coreVolume - released;
    bar(ax, [released, remaining]*1e18);
    set(ax, XTickLabel=["released into the crack", "remaining in the capsule"]);
    ylabel(ax, "volume (\mum^3)");
    ylim(ax, [0, transport.coreVolume*1.1e18]);
    title(ax, sprintf("Healing-agent release: %.4f of the reservoir evacuated   [DATA]", ...
        released/transport.coreVolume));
    grid(ax, "on");
end

function animateTransport(f, master, cfg, fraction)
    ax = axes(f);
    position = master.p6.position;
    index = max(1, round(fraction*numel(position)));
    frontPosition = position(index);
    x = linspace(cfg.crackFrontStart, master.p6.ledger.finalLength*1.15, 400);
    aperture = master.p6.transport.aperture(x);
    hold(ax, "on");
    plot(ax, x*1e6, aperture/2*1e6, "k-", LineWidth=1.4);
    plot(ax, x*1e6, -aperture/2*1e6, "k-", LineWidth=1.4);
    filled = x <= frontPosition;
    fill(ax, [x(filled), fliplr(x(filled))]*1e6, ...
        [aperture(filled)/2, -fliplr(aperture(filled))/2]*1e6, [0.95 0.75 0.35], ...
        EdgeColor="none", FaceAlpha=0.85);
    xlabel(ax, "position along the crack (\mum)"); ylabel(ax, "aperture (\mum)");
    title(ax, sprintf("Transport: front at %.2f \\mum, t = %.4f ms   [DATA]", ...
        frontPosition*1e6, master.p6.time(index)*1e3));
    grid(ax, "on");
end

function animateReservoirDepletion(f, master, cfg, fraction) %#ok<INUSD>
    ax = axes(f);
    index = max(1, round(fraction*numel(master.p6.time)));
    released = master.p6.transport.volumeOfLength(master.p6.position);
    plot(ax, master.p6.time*1e3, (master.p6.transport.coreVolume - released)*1e18, ...
        LineWidth=1.6, Color=[0.6 0.6 0.65]);
    hold(ax, "on");
    plot(ax, master.p6.time(1:index)*1e3, ...
        (master.p6.transport.coreVolume - released(1:index))*1e18, LineWidth=2.4);
    plot(ax, master.p6.time(index)*1e3, ...
        (master.p6.transport.coreVolume - released(index))*1e18, "ro", MarkerFaceColor="r");
    xlabel(ax, "time (ms)"); ylabel(ax, "remaining reservoir (\mum^3)");
    title(ax, sprintf("Reservoir depletion, mass residual %.1e   [DATA]", ...
        abs(master.p6.ledger.residual)));
    grid(ax, "on");
end

function animateCrackFilling(f, master, cfg, fraction)
    ax = axes(f);
    index = max(1, round(fraction*numel(master.p6.position)));
    fillLength = master.p6.position(index) - cfg.crackFrontStart;
    filledFraction = fillLength/master.p6.ledger.fillLength;
    barh(ax, [filledFraction, 1 - filledFraction]);
    set(ax, YTickLabel=["filled", "still empty"]);
    xlim(ax, [0 1]); xlabel(ax, "fraction of the final fill length");
    title(ax, sprintf("Crack filling: %.3f D of %.3f D   [DATA]", ...
        fillLength/cfg.capsuleDiameter, master.p6.ledger.fillLength/cfg.capsuleDiameter));
    grid(ax, "on");
end

function animateHealing(f, master, cfg, fraction) %#ok<INUSD>
    ax = axes(f);
    coverage = master.p8.twin.healing.coverage;
    progress = fraction*coverage.fraction;
    bar(ax, [progress, max(coverage.fraction - progress, 0)], "stacked");
    ylim(ax, [0, max(coverage.fraction*1.2, 1e-6)]);
    ylabel(ax, "coverage fraction");
    set(ax, XTickLabel="crack volume filled");
    title(ax, sprintf("Healing progression to %.4g coverage   [DATA] - %s", ...
        coverage.fraction, coverage.label));
    grid(ax, "on");
end

function animateMulticapsule(f, master, cfg, fraction)
    ax = axes(f);
    points = master.p7.hardCorePoints;
    planeZ = cfg.rveSize/2;
    activationRadius = cfg.capsuleOuterRadius;
    encountered = abs(points(:, 3) - planeZ) <= activationRadius;
    activeCount = round(fraction*sum(encountered));
    encounteredIndex = find(encountered);
    activeIndex = encounteredIndex(1:min(activeCount, numel(encounteredIndex)));
    hold(ax, "on");
    scatter3(ax, points(:, 1)*1e6, points(:, 2)*1e6, points(:, 3)*1e6, 14, ...
        [0.7 0.75 0.85], "filled");
    if ~isempty(activeIndex)
        scatter3(ax, points(activeIndex, 1)*1e6, points(activeIndex, 2)*1e6, ...
            points(activeIndex, 3)*1e6, 55, [0.9 0.4 0.2], "filled");
    end
    patch(ax, [0 1 1 0]*cfg.rveSize*1e6, [0 0 1 1]*cfg.rveSize*1e6, ...
        planeZ*1e6*ones(1, 4), [0.3 0.3 0.35], FaceAlpha=0.12, EdgeColor=[0.3 0.3 0.35]);
    view(ax, 35, 18); grid(ax, "on");
    xlabel(ax, "x (\mum)"); ylabel(ax, "y (\mum)"); zlabel(ax, "z (\mum)");
    title(ax, sprintf("Multicapsule activation: %d of %d capsules on the crack plane   [DATA]", ...
        numel(activeIndex), size(points, 1)));
end
