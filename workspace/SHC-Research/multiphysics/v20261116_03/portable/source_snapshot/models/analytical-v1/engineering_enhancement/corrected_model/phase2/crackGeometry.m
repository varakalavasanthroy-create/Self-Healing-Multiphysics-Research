function geometry = crackGeometry(cfg, options)
%CRACKGEOMETRY Tapered LEFM crack profile w(x) = k*sqrt(x).
%   GEOMETRY = CRACKGEOMETRY(CFG) returns the aperture at the front start and
%   at the crack mouth, the local and global taper measures, the crack volume
%   between them, and a sampled profile.
%
%   The LOCAL taper |dw/dx| = w/(2x) is the curvature criterion that decides
%   whether the parallel-plate Young-Laplace expression applies. It is NOT the
%   GLOBAL taper (wL - w0)/wL used to reject a Lucas-Washburn description.
%   Those are different quantities and are never conflated.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.NPoints (1,1) double {mustBePositive} = 400
    end
    k = cfg.crackApertureScale;
    x0 = cfg.crackFrontStart;
    xL = cfg.crackMouthPosition;
    guardRequire(x0 < xL, "crackGeometry: front start must be inside the crack");

    geometry.apertureScale = k;
    geometry.frontStart = x0;
    geometry.mouthPosition = xL;
    geometry.depth = cfg.crackDepth;
    geometry.aperture = @(x) crackAperture(k*sqrt(max(x, 0)));
    geometry.w0 = k*sqrt(x0);
    geometry.wL = k*sqrt(xL);
    geometry.localTaperAtFront = geometry.w0/(2*x0);
    geometry.localTaperAtMouth = geometry.wL/(2*xL);
    geometry.globalTaper = (geometry.wL - geometry.w0)/geometry.wL;
    geometry.parallelPlateValid = geometry.localTaperAtFront < 0.1;
    % Volume of the open crack between x0 and xL, integral of w(x)*depth dx.
    geometry.volume = 2/3*k*(xL^1.5 - x0^1.5)*geometry.depth;
    geometry.x = linspace(x0, xL, options.NPoints);
    geometry.w = geometry.aperture(geometry.x);
    geometry.note = "LOCAL taper governs curvature; GLOBAL taper governs the flow model choice";
end
