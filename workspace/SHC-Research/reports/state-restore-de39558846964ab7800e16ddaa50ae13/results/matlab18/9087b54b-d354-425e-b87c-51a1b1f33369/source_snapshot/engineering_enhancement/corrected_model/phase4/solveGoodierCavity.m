function solution = solveGoodierCavity(deviatoricAmplitude, meanStress, cfg)
%SOLVEGOODIERCAVITY Exact traction-free spherical cavity in an infinite matrix.
%   SOLUTION = SOLVEGOODIERCAVITY(S, SIGMAM, CFG) solves the classical Goodier
%   problem: a spherical cavity of radius equal to the capsule outer radius in
%   an infinite elastic matrix under a remote deviator of amplitude S and a
%   remote mean stress SIGMAM, with the cavity surface completely traction free.
%
%   This is the limiting case of the three-region solution as both the shell and
%   the core moduli tend to zero, and it is the benchmark against which the
%   three-region implementation is verified.
    arguments
        deviatoricAmplitude (1,1) double
        meanStress (1,1) double
        cfg (1,1) ProjectConfig = ProjectConfig()
    end
    kernels = threeRegionModeKernels();
    b = cfg.capsuleOuterRadius;
    [Km, Gm] = elasticToBulkShear(cfg.matrixE, cfg.matrixNu);
    num = cfg.matrixNu;
    matrixModes = [3, 4];

    farNormalised = deviatoricAmplitude/(2*Gm)*b^kernels.k(1);
    A = zeros(2, 2);
    for n = 1:2
        v = kernels.block{matrixModes(n)}(1.0, Gm, num);
        A(1, n) = v(3);
        A(2, n) = v(4);
    end
    farBlock = kernels.block{1}(1.0, Gm, num)*farNormalised;
    rhs = [-farBlock(3); -farBlock(4)];
    [x, report] = solveEquilibrated(A, rhs);

    solution.matrixNormalised = [farNormalised; 0; x(1); x(2)];
    solution.radiusScale = b;
    solution.matrixShear = Gm;
    solution.matrixNu = num;
    solution.matrixBulk = Km;
    solution.conditionNumber = report.conditionEquilibrated;

    % Hydrostatic part: u = C*r + D/r^2 with sigma_rr(b) = 0.
    farStrain = meanStress/(3*Km);
    solution.matrixC = farStrain;
    solution.matrixD = 3*Km*farStrain*b^3/(4*Gm);
    solution.C0 = 3*Km*farStrain - 4*Gm*solution.matrixD/b^3;
    solution.C2 = 0;
    solution.deviatoricAmplitude = deviatoricAmplitude;
    solution.meanStress = meanStress;

    % Verify the cavity surface is traction free to machine precision.
    total = zeros(4, 1);
    for i = 1:4
        if solution.matrixNormalised(i) ~= 0
            total = total + solution.matrixNormalised(i)*kernels.block{i}(1.0, Gm, num);
        end
    end
    scale = max(abs(deviatoricAmplitude), eps);
    solution.tractionResidualNormal = abs(total(3)/b)/scale;
    solution.tractionResidualShear = abs(total(4)/b)/scale;
    solution.hydrostaticResidual = abs(solution.C0)/max(abs(meanStress), eps);
    solution.maxResidual = max([solution.tractionResidualNormal, ...
        solution.tractionResidualShear, solution.hydrostaticResidual]);

    % Hoop stress at the cavity equator, the classical Goodier stress
    % concentration used as the comparison quantity.
    hydrostaticSolution = struct("shellBulk", Km, "shellShear", Gm, ...
        "shellA", solution.matrixC, "shellB", solution.matrixD, ...
        "matrixBulk", Km, "matrixShear", Gm, "matrixC", solution.matrixC, ...
        "matrixD", solution.matrixD);
    deviatoricSolution = struct("radiusScale", b, ...
        "matrixNormalised", solution.matrixNormalised, ...
        "matrixShear", Gm, "matrixNu", num, ...
        "shellNormalised", solution.matrixNormalised, ...
        "shellShear", Gm, "shellNu", num);
    field = threeRegionStressField(deviatoricSolution, hydrostaticSolution, ...
        b, linspace(0, pi, 361), "matrix");
    solution.peakHoopStress = max(field.maxPrincipal(:));
    solution.stressConcentrationFactor = solution.peakHoopStress/ ...
        max(abs(meanStress + deviatoricAmplitude), eps);
end
