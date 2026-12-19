function solution = solveThreeRegionHydrostatic(meanStress, cfg, options)
%SOLVETHREEREGIONHYDROSTATIC Exact n = 0 solution for core, shell and matrix.
%   SOLUTION = SOLVETHREEREGIONHYDROSTATIC(SIGMAM, CFG) solves the spherically
%   symmetric part of the three-region problem under remote mean stress SIGMAM.
%
%   In each elastic region the radial displacement has the form
%       u(r) = A*r + B/r^2
%   and the stresses are
%       sigma_rr     = 3*K*A - 4*G*B/r^3
%       sigma_thetatheta = sigma_phiphi = 3*K*A + 2*G*B/r^3
%   The liquid core carries a uniform pressure p_core with u(r) = -p_core*r/(3*Kc).
%
%   The unknowns are the core pressure, the two shell constants and the matrix
%   decaying constant. As in the deviatoric problem the radius is normalised by
%   the outer radius so that the 1/r^3 and r terms share a scale.
%
%   SOLUTION.C0 is sigma_rr at the outer capsule surface and SOLUTION.coreP is
%   the pressure that the shell transmits to the healing agent.
    arguments
        meanStress (1,1) double
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.CoreBulkModulus (1,1) double = cfg.coreBulkModulus
    end
    a = cfg.capsuleInnerRadius;
    b = cfg.capsuleOuterRadius;
    [Ks, Gs] = elasticToBulkShear(cfg.shellE, cfg.shellNu);
    [Km, Gm] = elasticToBulkShear(cfg.matrixE, cfg.matrixNu);
    Kc = options.CoreBulkModulus;
    guardRequire(Kc > 0, "solveThreeRegionHydrostatic: core bulk modulus must be > 0");

    alpha = a/b;
    farStrain = meanStress/(3*Km);

    % Unknowns: [p_core, As, Btilde_s, Dtilde_m] with B = Btilde*b^3.
    A = zeros(4, 4);
    rhs = zeros(4, 1);
    % Inner interface r = a: displacement continuity (divided through by b).
    A(1, 1) = -alpha/(3*Kc);
    A(1, 2) = -alpha;
    A(1, 3) = -1/alpha^2;
    % Inner interface: radial traction continuity, sigma_rr = -p_core.
    A(2, 1) = 1;
    A(2, 2) = 3*Ks;
    A(2, 3) = -4*Gs/alpha^3;
    % Outer interface r = b: displacement continuity.
    A(3, 2) = 1;
    A(3, 3) = 1;
    A(3, 4) = -1;
    rhs(3) = farStrain;
    % Outer interface: radial traction continuity.
    A(4, 2) = 3*Ks;
    A(4, 3) = -4*Gs;
    A(4, 4) = 4*Gm;
    rhs(4) = 3*Km*farStrain;

    [x, solveReport] = solveEquilibrated(A, rhs);
    solution.coreP = x(1);
    solution.shellA = x(2);
    solution.shellB = x(3)*b^3;
    solution.matrixD = x(4)*b^3;
    solution.matrixC = farStrain;
    solution.conditionNumber = solveReport.conditionEquilibrated;
    solution.conditionNumberRaw = solveReport.conditionRaw;
    solution.linearSystemResidual = solveReport.relativeResidual;
    solution.radiusScale = b;
    solution.shellBulk = Ks;
    solution.shellShear = Gs;
    solution.matrixBulk = Km;
    solution.matrixShear = Gm;
    solution.C0 = 3*Km*farStrain - 4*Gm*solution.matrixD/b^3;
    solution.meanStress = meanStress;

    shellRadialAtB = 3*Ks*solution.shellA - 4*Gs*solution.shellB/b^3;
    shellRadialAtA = 3*Ks*solution.shellA - 4*Gs*solution.shellB/a^3;
    scale = max(abs(meanStress), eps);
    solution.tractionResidualOuter = abs(solution.C0 - shellRadialAtB)/scale;
    solution.tractionResidualInner = abs(-solution.coreP - shellRadialAtA)/scale;
    solution.maxResidual = max(solution.tractionResidualOuter, solution.tractionResidualInner);

    solution.shellRadialStress = @(r) 3*Ks*solution.shellA - 4*Gs*solution.shellB./r.^3;
    solution.shellHoopStress = @(r) 3*Ks*solution.shellA + 2*Gs*solution.shellB./r.^3;
end
