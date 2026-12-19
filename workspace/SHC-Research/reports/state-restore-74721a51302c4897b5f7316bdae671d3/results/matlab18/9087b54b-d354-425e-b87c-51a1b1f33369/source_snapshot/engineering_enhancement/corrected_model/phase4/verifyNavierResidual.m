function report = verifyNavierResidual()
%VERIFYNAVIERRESIDUAL Confirm every n = 2 mode satisfies the Navier equations.
%   REPORT = VERIFYNAVIERRESIDUAL() checks that both axisymmetric equilibrium
%   residuals vanish identically for all four modes. This is the verification
%   that the modes were derived, not assumed: a mode that fails here would make
%   every downstream stress meaningless.
    kernels = threeRegionModeKernels();
    residual = kernels.navierResidual;
    report.symbolicZero = false(size(residual));
    for i = 1:numel(residual)
        report.symbolicZero(i) = isequal(simplify(residual(i), Steps=60), sym(0));
    end
    % Independent numerical spot check at arbitrary interior points.
    testR = [0.3, 0.7, 1.4, 2.9];
    testTheta = [0.2, 0.9, 1.7, 2.6];
    testNu = 0.37;
    testG = 1.1e9;
    numericResidual = zeros(2, 4);
    for i = 1:4
        values = double(subs(residual(:, i), ...
            {sym("r"), sym("theta"), sym("G"), sym("nu")}, ...
            {testR(i), testTheta(i), testG, testNu}));
        numericResidual(:, i) = abs(values);
    end
    report.numericResidual = numericResidual;
    report.maxNumericResidual = max(numericResidual(:));
    report.pass = all(report.symbolicZero(:)) && report.maxNumericResidual < 1e-6;
    guardRequire(report.pass, ...
        "verifyNavierResidual: an n = 2 mode does not satisfy the Navier equations");
end
