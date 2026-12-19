function result = pdeIndependentCrossCheck(cfg, options)
%PDEINDEPENDENTCROSSCHECK PDE Toolbox independent numerical cross-check.
%   RESULT = PDEINDEPENDENTCROSSCHECK(CFG) solves the capsule mechanics with
%   axisymmetric finite elements, independently of the analytical three-region
%   series, and compares the two.
%
%   WHY AXISYMMETRIC, NOT PLANE STRAIN
%     The far field is sigma_rr = sigma_theta = p with sigma_zz = 2*nu*p. In any
%     plane perpendicular to z the in-plane state is equibiaxial, so a
%     plane-strain section is fully axisymmetric and its n = 2 response is
%     identically zero. C2 would come out as zero by construction rather than as
%     a result. An axisymmetric (r, z) model keeps the radial and axial
%     components distinct, which is what generates the n = 2 response.
%
%   WHY SUPERPOSITION, NOT ONE MODEL WITH A LIQUID CORE
%     The analytical model has a true inviscid core: bulk stiffness, zero shear.
%     Representing that directly as a nearly incompressible solid fails. A
%     measured sweep of the core shear ratio gives peak stresses of 17.5, 19.1,
%     26.1 and 27.2 MPa at ratios of 1e-2, 1e-3, 1e-4 and 1e-5: the answer
%     diverges as the shear modulus falls instead of converging, which is
%     classic volumetric locking in displacement-based elements as Poisson's
%     ratio approaches one half. Choosing the ratio that happens to agree best
%     would be fitting the check to the answer it is supposed to test.
%
%     The problem is linear, so it separates exactly into two parts that each
%     avoid the difficulty:
%
%       DEVIATORIC (n = 2)   An inviscid core transmits no shear and no
%           deviatoric normal traction, so its exact mechanical effect is a
%           TRACTION-FREE inner surface. The core is removed from the model
%           entirely and the shell's inner boundary is left unloaded. No
%           incompressible material appears anywhere, so no locking is possible.
%           Far field: sigma_rr = sigma_theta = (1-2*nu)/3*p, sigma_zz = (4*nu-2)/3*p.
%
%       HYDROSTATIC (n = 0)  Under spherically symmetric loading the core's
%           displacement field is u = A*r, a uniform dilatation whose strain is
%           purely volumetric. The core's SHEAR modulus therefore does no work
%           and cannot affect the result; only its bulk modulus does. The core
%           is modelled as an ordinary compressible solid with the correct bulk
%           modulus and a comfortable Poisson ratio of 0.3, which is
%           well-conditioned. Far field: sigma_rr = sigma_zz = sigma_m.
%
%     The two solutions are added. Each is exact for its own part, and neither
%     needs a near-incompressible element.
%
%   WHAT THIS IS NOT
%     A PDE TOOLBOX INDEPENDENT NUMERICAL CROSS-CHECK: a second numerical
%     opinion computed in MATLAB by a different method. It is NOT ANSYS
%     validation and does not satisfy the ANSYS gate. Agreement means the
%     mathematics is solved correctly, not that the model matches reality.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.MeshLevels (1,:) double = [0.50, 0.30, 0.18, 0.10]
        options.DomainFactor (1,1) double {mustBePositive} = 40
        options.Verbose (1,1) logical = true
    end
    result.label = "PDE TOOLBOX INDEPENDENT NUMERICAL CROSS-CHECK";
    result.isAnsysValidation = false;
    result.method = "axisymmetric finite elements, deviatoric and hydrostatic parts superposed";
    dependencies = checkDependencies(Verbose=false);
    if ~dependencies.hasPde
        result.status = "NOT_EXECUTED";
        result.reason = "Partial Differential Equation Toolbox is not available in this session.";
        result.convergence = table();
        result.comparison = table();
        return
    end

    analytical = crackTipShellStress(cfg);
    state = analytical.farFieldState;
    p = state.p;
    nu = cfg.matrixNu;
    a = cfg.capsuleInnerRadius;
    b = cfg.capsuleOuterRadius;
    domain = options.DomainFactor*b;

    % Far-field decomposition, identical to the analytical split.
    meanStress = state.sigmaM;
    deviatoricRadial = state.SXX;
    deviatoricAxial = state.SZZ;

    levels = numel(options.MeshLevels);
    meshScale = options.MeshLevels(:);
    shellElementSize = zeros(levels, 1);
    elements = zeros(levels, 1);
    degreesOfFreedom = zeros(levels, 1);
    peakShellStress = zeros(levels, 1);
    peakAngleDeg = zeros(levels, 1);
    peakRadiusOverOuter = zeros(levels, 1);
    interfaceC0 = zeros(levels, 1);
    interfaceC2 = zeros(levels, 1);
    solveSeconds = zeros(levels, 1);

    for i = 1:levels
        timer = tic;
        shellSize = meshScale(i)*(b - a);
        deviatoric = solvePart("deviatoric", a, b, domain, shellSize, cfg, ...
            deviatoricRadial, deviatoricAxial);
        hydrostatic = solvePart("hydrostatic", a, b, domain, shellSize, cfg, ...
            meanStress, meanStress);
        combined = superposeParts(deviatoric, hydrostatic, a, b);

        shellElementSize(i) = shellSize;
        elements(i) = deviatoric.elements + hydrostatic.elements;
        degreesOfFreedom(i) = deviatoric.degreesOfFreedom + hydrostatic.degreesOfFreedom;
        peakShellStress(i) = combined.peakStress;
        peakAngleDeg(i) = combined.peakAngleDeg;
        peakRadiusOverOuter(i) = combined.peakRadius/b;
        interfaceC0(i) = combined.c0;
        interfaceC2(i) = combined.c2;
        solveSeconds(i) = toc(timer);
        if options.Verbose
            fprintf("  PDE level %d: %d dof, peak %.4f MPa at %.2f deg, C0 %.4f, C2 %.4f (%.1f s)\n", ...
                i, degreesOfFreedom(i), peakShellStress(i)/1e6, peakAngleDeg(i), ...
                interfaceC0(i)/1e6, interfaceC2(i)/1e6, solveSeconds(i));
        end
    end

    relativeChange = [NaN; abs(diff(peakShellStress))./peakShellStress(1:end - 1)];
    result.convergence = table(meshScale, shellElementSize, elements, degreesOfFreedom, ...
        peakShellStress, peakAngleDeg, peakRadiusOverOuter, interfaceC0, interfaceC2, ...
        solveSeconds, relativeChange);

    finest = levels;
    quantity = ["peak shell principal stress"; "peak angular position"; ...
        "peak radial position r/b"; "interface traction C0"; "interface traction C2"];
    analyticalValue = [analytical.maxPrincipal; analytical.peakThetaDeg; ...
        analytical.peakRadiusOverOuter; analytical.C0; analytical.C2];
    pdeValue = [peakShellStress(finest); peakAngleDeg(finest); ...
        peakRadiusOverOuter(finest); interfaceC0(finest); interfaceC2(finest)];
    absoluteDifference = abs(pdeValue - analyticalValue);
    relativeDifference = absoluteDifference./max(abs(analyticalValue), eps);
    % An angular position is judged in degrees; a peak at zero degrees has no
    % meaningful relative error.
    relativeDifference(2) = NaN;
    result.comparison = table(quantity, analyticalValue, pdeValue, absoluteDifference, relativeDifference);

    result.status = "EXECUTED";
    result.meshConverged = relativeChange(end) < 0.02;
    result.finestRelativeChange = relativeChange(end);
    result.peakStressRelativeDifference = relativeDifference(1);
    result.c0RelativeDifference = relativeDifference(4);
    result.c2RelativeDifference = relativeDifference(5);
    result.peakAngleAbsoluteDifferenceDeg = absoluteDifference(2);
    result.peakLocationAgrees = absoluteDifference(2) < 15 && absoluteDifference(3) < 0.15;
    result.analyticalPeak = analytical.maxPrincipal;
    result.pdePeak = peakShellStress(finest);
    result.domainFactor = options.DomainFactor;
end

function part = solvePart(mode, a, b, domain, shellSize, cfg, radialFarField, axialFarField)
%SOLVEPART Solve one superposition part and return its shell stress field.
    model = createpde("structural", "static-axisymmetric");
    rectangle = [3; 4; 0; domain; domain; 0; 0; 0; domain; domain];
    outerCircle = [1; 0; 0; b];
    innerCircle = [1; 0; 0; a];
    rows = numel(rectangle);
    outerCircle = [outerCircle; zeros(rows - numel(outerCircle), 1)];
    innerCircle = [innerCircle; zeros(rows - numel(innerCircle), 1)];
    % DECSG requires a padded CHAR matrix for its name space, so char arrays are
    % required here rather than the double-quoted strings used elsewhere.
    nameSpace = char('RQ', 'C1', 'C2')';
    geometry = [rectangle, outerCircle, innerCircle];
    switch mode
        case "deviatoric"
            % Core removed: an inviscid core transmits no deviatoric traction,
            % so a traction-free cavity is its exact mechanical equivalent.
            formula = '((RQ+C1)*RQ)-C2';
            expectedFaces = 2;
        case "hydrostatic"
            formula = '(RQ+C1+C2)*RQ';
            expectedFaces = 3;
    end
    decomposed = decsg(geometry, formula, nameSpace);
    geometryFromEdges(model, decomposed);

    generateMesh(model, Hmax=domain/6, GeometricOrder="linear");
    faces = classifyNestedFaces(model, expectedFaces);
    switch mode
        case "deviatoric"
            structuralProperties(model, Face=faces(1), ...
                YoungsModulus=cfg.shellE, PoissonsRatio=cfg.shellNu);
            structuralProperties(model, Face=faces(2), ...
                YoungsModulus=cfg.matrixE, PoissonsRatio=cfg.matrixNu);
        case "hydrostatic"
            % Under spherically symmetric loading the core deforms as a uniform
            % dilatation, so its shear modulus does no work. Only the bulk
            % modulus matters, and a Poisson ratio of 0.3 keeps the element
            % well-conditioned instead of locking.
            corePoisson = 0.3;
            coreYoung = 3*cfg.coreBulkModulus*(1 - 2*corePoisson);
            structuralProperties(model, Face=faces(1), ...
                YoungsModulus=coreYoung, PoissonsRatio=corePoisson);
            structuralProperties(model, Face=faces(2), ...
                YoungsModulus=cfg.shellE, PoissonsRatio=cfg.shellNu);
            structuralProperties(model, Face=faces(3), ...
                YoungsModulus=cfg.matrixE, PoissonsRatio=cfg.matrixNu);
    end

    edges = classifyEdges(model, a, b, domain);
    structuralBoundaryLoad(model, Edge=edges.outerRadial, Pressure=-radialFarField);
    structuralBoundaryLoad(model, Edge=edges.top, Pressure=-axialFarField);
    structuralBC(model, Edge=edges.symmetry, ZDisplacement=0);

    generateMesh(model, Hmax=domain/8, Hedge={edges.capsule, shellSize}, ...
        Hgrad=1.3, GeometricOrder="quadratic");
    solution = solve(model);

    nodes = model.Mesh.Nodes;
    part.mode = mode;
    part.nodes = nodes;
    part.radius = vecnorm(nodes, 2, 1);
    part.theta = atan2(nodes(1, :), nodes(2, :));
    % Axisymmetric structural results use the geometry axes: x is radial, y is
    % axial, and the circumferential component is reported as "hoop".
    part.srr = solution.Stress.xx(:)';
    part.szz = solution.Stress.yy(:)';
    part.srz = solution.Stress.xy(:)';
    part.shh = solution.Stress.hoop(:)';
    part.elements = size(model.Mesh.Elements, 2);
    part.degreesOfFreedom = 2*size(nodes, 2);
end

function combined = superposeParts(deviatoric, hydrostatic, a, b)
%SUPERPOSEPARTS Add the two parts on a common set of sample points.
%   The two models have different meshes, so the hydrostatic part is
%   interpolated onto the deviatoric mesh before adding. Linear elasticity makes
%   the superposition exact; only the interpolation is approximate, and it acts
%   on a smooth field away from the removed core.
    query = deviatoric.nodes;
    srr = deviatoric.srr + interpolateField(hydrostatic, hydrostatic.srr, query);
    szz = deviatoric.szz + interpolateField(hydrostatic, hydrostatic.szz, query);
    srz = deviatoric.srz + interpolateField(hydrostatic, hydrostatic.srz, query);
    shh = deviatoric.shh + interpolateField(hydrostatic, hydrostatic.shh, query);

    radius = deviatoric.radius;
    theta = deviatoric.theta;
    meanInPlane = (srr + szz)/2;
    mohrRadius = sqrt(((srr - szz)/2).^2 + srz.^2);
    maxPrincipal = max(meanInPlane + mohrRadius, shh);

    inShell = radius >= a*(1 - 1e-6) & radius <= b*(1 + 1e-6);
    guardRequire(any(inShell), "pdeIndependentCrossCheck: no mesh nodes inside the shell");
    shellValues = maxPrincipal(inShell);
    shellRadius = radius(inShell);
    shellTheta = theta(inShell);
    [combined.peakStress, index] = max(shellValues);
    combined.peakRadius = shellRadius(index);
    combined.peakAngleDeg = rad2deg(shellTheta(index));

    % Compare the SAME observable: interface traction at r=b. A finite band
    % b<=r<=1.12b mixes physical radial decay into C0/C2 and cannot be compared
    % with analytical interface coefficients, even on an infinitely fine mesh.
    t = linspace(0,pi/2,361);
    interfaceQuery = b*[sin(t);cos(t)];
    interfaceRR = interpolateField(deviatoric,deviatoric.srr,interfaceQuery) + ...
        interpolateField(hydrostatic,hydrostatic.srr,interfaceQuery);
    interfaceZZ = interpolateField(deviatoric,deviatoric.szz,interfaceQuery) + ...
        interpolateField(hydrostatic,hydrostatic.szz,interfaceQuery);
    interfaceRZ = interpolateField(deviatoric,deviatoric.srz,interfaceQuery) + ...
        interpolateField(hydrostatic,hydrostatic.srz,interfaceQuery);
    % Unit normal on a sphere in cylindrical components is
    % n = (sin theta, 0, cos theta), so sigma_RR = n' * sigma * n.
    sphericalRadial = interfaceRR.*sin(t).^2 + interfaceZZ.*cos(t).^2 + ...
        2*interfaceRZ.*sin(t).*cos(t);
    legendreP2 = (3*cos(t).^2 - 1)/2;
    design = [ones(numel(t), 1), legendreP2(:)];
    weights = sqrt(sin(t(:)));
    coefficients = (design.*weights)\(sphericalRadial(:).*weights);
    combined.c0 = coefficients(1);
    combined.c2 = coefficients(2);
end

function values = interpolateField(part, field, query)
%INTERPOLATEFIELD Scattered interpolation of one part's field onto query points.
    interpolant = scatteredInterpolant(part.nodes(1, :)', part.nodes(2, :)', ...
        field(:), "linear", "nearest");
    values = interpolant(query(1, :)', query(2, :)')';
end

function faces = classifyNestedFaces(model, expectedFaces)
%CLASSIFYNESTEDFACES Order the nested regions from innermost to outermost.
%   ISINTERIOR is not defined for a pde.AnalyticGeometry in this release, so
%   point-in-face testing is unavailable. The regions are strictly nested about
%   the origin, so ordering faces by mean element radius identifies them without
%   relying on the order DECSG happened to number them in.
    faceCount = model.Geometry.NumFaces;
    guardRequire(faceCount == expectedFaces, ...
        sprintf("pdeIndependentCrossCheck: expected %d faces, geometry has %d", ...
        expectedFaces, faceCount));
    meanRadius = zeros(faceCount, 1);
    for f = 1:faceCount
        elementIds = findElements(model.Mesh, "region", Face=f);
        nodeIds = unique(model.Mesh.Elements(:, elementIds));
        points = model.Mesh.Nodes(:, nodeIds);
        meanRadius(f) = mean(vecnorm(points, 2, 1));
    end
    [~, faces] = sort(meanRadius);
    faces = faces(:)';
end

function edges = classifyEdges(model, a, b, domain)
%CLASSIFYEDGES Sort geometry edges into axis, symmetry, outer and capsule sets.
    edges = struct("axis", [], "symmetry", [], "outerRadial", [], "top", [], "capsule", []);
    tolerance = 1e-6*domain;
    for e = 1:model.Geometry.NumEdges
        nodeIds = findNodes(model.Mesh, "region", Edge=e);
        points = model.Mesh.Nodes(:, nodeIds);
        r = points(1, :);
        z = points(2, :);
        radius = vecnorm(points, 2, 1);
        if all(abs(r) < tolerance)
            edges.axis(end + 1) = e; %#ok<AGROW>
        elseif all(abs(z) < tolerance)
            edges.symmetry(end + 1) = e; %#ok<AGROW>
        elseif all(abs(r - domain) < tolerance)
            edges.outerRadial(end + 1) = e; %#ok<AGROW>
        elseif all(abs(z - domain) < tolerance)
            edges.top(end + 1) = e; %#ok<AGROW>
        elseif all(abs(radius - a) < 0.02*a) || all(abs(radius - b) < 0.02*b)
            edges.capsule(end + 1) = e; %#ok<AGROW>
        end
    end
    guardRequire(~isempty(edges.outerRadial) && ~isempty(edges.top), ...
        "pdeIndependentCrossCheck: outer loading boundaries not identified");
    guardRequire(~isempty(edges.symmetry), ...
        "pdeIndependentCrossCheck: symmetry plane not identified");
    guardRequire(~isempty(edges.capsule), ...
        "pdeIndependentCrossCheck: capsule interface edges not identified");
end
