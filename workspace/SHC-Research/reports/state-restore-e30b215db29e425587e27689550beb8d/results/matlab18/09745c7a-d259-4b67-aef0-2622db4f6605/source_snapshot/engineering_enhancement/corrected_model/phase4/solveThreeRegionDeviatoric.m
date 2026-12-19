function solution = solveThreeRegionDeviatoric(deviatoricAmplitude, cfg, options)
%SOLVETHREEREGIONDEVIATORIC Exact n = 2 solution for core, shell and matrix.
%   SOLUTION = SOLVETHREEREGIONDEVIATORIC(S, CFG) solves the deviatoric part of
%   the three-region problem: an inviscid liquid or elastic core, a PMMA shell
%   and an infinite epoxy matrix carrying a remote axisymmetric deviator of
%   amplitude S.
%
%   The solution is exact. There is no chi interpolation, no effective modulus
%   G_eff and no blending between the cavity and far-field limits: the mode
%   amplitudes come from solving the interface conditions directly.
%
%   Liquid core (default)
%     Six unknowns: four shell amplitudes and two decaying matrix amplitudes.
%     Conditions: sigma_rr and sigma_rtheta vanish on the inner shell surface,
%     because an inviscid liquid supports no deviatoric traction; and u_r,
%     u_theta, sigma_rr and sigma_rtheta are all continuous at the outer surface.
%
%   Elastic core
%     Eight unknowns: two regular core amplitudes, four shell amplitudes and two
%     decaying matrix amplitudes, with full continuity at both interfaces.
%
%   Conditioning
%     The modes span r^3 to r^-4. At a capsule radius of order 1e-5 m that is a
%     dynamic range near 1e38, which makes the raw interface matrix numerically
%     singular. The radius is therefore normalised by the outer radius b before
%     assembly, and the unknowns are the normalised amplitudes Atilde = A*b^k.
%     Every row is then homogeneous in scale, the condition number drops to
%     order 1e3, and the physical amplitudes are recovered exactly afterwards.
%
%   SOLUTION.C2 is the amplitude of sigma_rr at the outer capsule surface, the
%   Phase 4 regression benchmark.
    arguments
        deviatoricAmplitude (1,1) double
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Core (1,1) string {mustBeMember(options.Core, ["liquid", "elastic"])} = "liquid"
        options.CoreE (1,1) double = 3.0e9
        options.CoreNu (1,1) double = 0.30
    end
    kernels = threeRegionModeKernels();
    a = cfg.capsuleInnerRadius;
    b = cfg.capsuleOuterRadius;
    checkGeometry(b, cfg.shellThickness);
    [~, Gs] = elasticToBulkShear(cfg.shellE, cfg.shellNu);
    [~, Gm] = elasticToBulkShear(cfg.matrixE, cfg.matrixNu);
    nus = cfg.shellNu;
    num = cfg.matrixNu;

    rhoA = a/b;
    rhoB = 1.0;
    matrixModes = [3, 4];                 % kernel indices of k = -2 and k = -4
    farAmplitude = deviatoricAmplitude/(2*Gm);
    farNormalised = farAmplitude*b^kernels.k(1);

    Gc = NaN;
    nuc = NaN;
    switch options.Core
        case "liquid"
            A = zeros(6, 6);
            rhs = zeros(6, 1);
            for j = 1:4
                v = kernels.block{j}(rhoA, Gs, nus);
                A(1, j) = v(3);
                A(2, j) = v(4);
                A(3:6, j) = kernels.block{j}(rhoB, Gs, nus);
            end
            for n = 1:2
                A(3:6, 4 + n) = -kernels.block{matrixModes(n)}(rhoB, Gm, num);
            end
            rhs(3:6) = kernels.block{1}(rhoB, Gm, num)*farNormalised;
            [x, solveReport] = solveEquilibrated(A, rhs);
            shellNormalised = x(1:4);
            matrixNormalised = [farNormalised; 0; x(5); x(6)];
            coreNormalised = zeros(4, 1);
        case "elastic"
            checkPoisson(options.CoreNu, "coreNu");
            [~, Gc] = elasticToBulkShear(options.CoreE, options.CoreNu);
            nuc = options.CoreNu;
            A = zeros(8, 8);
            rhs = zeros(8, 1);
            for n = 1:2                   % regular core modes k = 1 and k = 3
                A(1:4, n) = kernels.block{n}(rhoA, Gc, nuc);
            end
            for j = 1:4
                A(1:4, 2 + j) = -kernels.block{j}(rhoA, Gs, nus);
                A(5:8, 2 + j) = kernels.block{j}(rhoB, Gs, nus);
            end
            for n = 1:2
                A(5:8, 6 + n) = -kernels.block{matrixModes(n)}(rhoB, Gm, num);
            end
            rhs(5:8) = kernels.block{1}(rhoB, Gm, num)*farNormalised;
            [x, solveReport] = solveEquilibrated(A, rhs);
            coreNormalised = [x(1); x(2); 0; 0];
            shellNormalised = x(3:6);
            matrixNormalised = [farNormalised; 0; x(7); x(8)];
    end

    solution.core = options.Core;
    solution.radiusScale = b;
    solution.modeK = kernels.k;
    solution.farAmplitude = farAmplitude;
    solution.deviatoricAmplitude = deviatoricAmplitude;
    solution.shellNormalised = shellNormalised;
    solution.matrixNormalised = matrixNormalised;
    solution.coreNormalised = coreNormalised;
    solution.shellAmplitude = shellNormalised(:)./(b.^kernels.k(:));
    solution.matrixAmplitude = matrixNormalised(:)./(b.^kernels.k(:));
    solution.coreAmplitude = coreNormalised(:)./(b.^kernels.k(:));
    solution.shellShear = Gs;
    solution.shellNu = nus;
    solution.matrixShear = Gm;
    solution.matrixNu = num;
    solution.coreShear = Gc;
    solution.coreNu = nuc;
    solution.conditionNumber = solveReport.conditionEquilibrated;
    solution.conditionNumberRaw = solveReport.conditionRaw;
    solution.linearSystemResidual = solveReport.relativeResidual;

    matrixAtB = blockSum(kernels, matrixNormalised, rhoB, Gm, num, b);
    shellAtB = blockSum(kernels, shellNormalised, rhoB, Gs, nus, b);
    shellAtA = blockSum(kernels, shellNormalised, rhoA, Gs, nus, b);
    solution.C2 = matrixAtB(3);
    solution.C2Shear = matrixAtB(4);

    scale = max(abs(deviatoricAmplitude), eps);
    solution.tractionResidualOuterNormal = abs(matrixAtB(3) - shellAtB(3))/scale;
    solution.tractionResidualOuterShear = abs(matrixAtB(4) - shellAtB(4))/scale;
    solution.displacementResidualOuterRadial = ...
        abs(matrixAtB(1) - shellAtB(1))/max(abs(shellAtB(1)), eps);
    solution.displacementResidualOuterTangential = ...
        abs(matrixAtB(2) - shellAtB(2))/max(abs(shellAtB(2)), eps);
    if options.Core == "liquid"
        solution.tractionResidualInnerNormal = abs(shellAtA(3))/scale;
        solution.tractionResidualInnerShear = abs(shellAtA(4))/scale;
    else
        coreAtA = blockSum(kernels, coreNormalised, rhoA, Gc, nuc, b);
        solution.tractionResidualInnerNormal = abs(shellAtA(3) - coreAtA(3))/scale;
        solution.tractionResidualInnerShear = abs(shellAtA(4) - coreAtA(4))/scale;
    end
    solution.maxResidual = max([solution.tractionResidualOuterNormal, ...
        solution.tractionResidualOuterShear, solution.tractionResidualInnerNormal, ...
        solution.tractionResidualInnerShear, ...
        solution.displacementResidualOuterRadial, ...
        solution.displacementResidualOuterTangential]);
end

function total = blockSum(kernels, normalisedAmplitudes, rho, G, nu, radiusScale)
%BLOCKSUM Superpose mode blocks; traction rows carry the 1/b scale factor.
    total = zeros(4, 1);
    for i = 1:4
        if normalisedAmplitudes(i) ~= 0
            total = total + normalisedAmplitudes(i)*kernels.block{i}(rho, G, nu);
        end
    end
    total(3:4) = total(3:4)/radiusScale;
end
