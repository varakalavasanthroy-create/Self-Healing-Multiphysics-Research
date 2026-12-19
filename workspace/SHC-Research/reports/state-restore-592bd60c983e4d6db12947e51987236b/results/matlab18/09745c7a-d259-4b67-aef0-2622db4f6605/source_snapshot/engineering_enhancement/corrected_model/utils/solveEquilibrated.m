function [x, report] = solveEquilibrated(A, b)
%SOLVEEQUILIBRATED Solve A*x = b after two-sided equilibration.
%   [X, REPORT] = SOLVEEQUILIBRATED(A, B) scales the rows and columns of A to
%   unit infinity norm before solving, then undoes the column scaling.
%
%   Why this is needed here. The three-region interface conditions mix
%   displacement rows of order one with traction rows of order the shear
%   modulus, and mode amplitudes spanning r^3 to r^-4. The raw matrix is
%   numerically singular even though the underlying problem is perfectly well
%   posed. Equilibration is an exact similarity of the linear system: it changes
%   the arithmetic, never the solution.
%
%   REPORT carries the condition number before and after scaling and the
%   relative residual of the recovered solution.
    arguments
        A double
        b double
    end
    rowScale = max(abs(A), [], 2);
    rowScale(rowScale == 0) = 1;
    scaledA = A./rowScale;
    scaledB = b./rowScale;
    colScale = max(abs(scaledA), [], 1);
    colScale(colScale == 0) = 1;
    scaledA = scaledA./colScale;

    warningState = warning("off", "MATLAB:nearlySingularMatrix");
    cleanup = onCleanup(@() warning(warningState));
    y = scaledA\scaledB;
    x = y(:)./colScale(:);

    report.conditionRaw = cond(A);
    report.conditionEquilibrated = cond(scaledA);
    residual = A*x - b;
    report.relativeResidual = norm(residual)/max(norm(b), eps);
end
