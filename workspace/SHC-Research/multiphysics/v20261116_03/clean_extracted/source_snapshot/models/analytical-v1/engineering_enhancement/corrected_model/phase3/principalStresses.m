function [principal, vonMises] = principalStresses(sigmaXX, sigmaYY, sigmaZZ, sigmaXY)
%PRINCIPALSTRESSES Principal stresses and von Mises equivalent stress.
%   [PRINCIPAL, VONMISES] = PRINCIPALSTRESSES(SXX, SYY, SZZ, SXY) returns an
%   N-by-3 array of principal stresses sorted in descending order, together with
%   the von Mises equivalent stress.
%
%   The out-of-plane direction is principal because SIGMAXZ = SIGMAYZ = 0 for
%   the Mode-I plane problem, so the in-plane eigenvalue problem is solved in
%   closed form and SIGMAZZ is inserted directly.
%
%   The maximum principal stress is the brittle failure quantity used in
%   Phase 5. VONMISES is reported as a diagnostic only and is never used as the
%   primary rupture criterion for the brittle PMMA shell.
    arguments
        sigmaXX double
        sigmaYY double
        sigmaZZ double
        sigmaXY double
    end
    mean2D = (sigmaXX + sigmaYY)/2;
    radius = sqrt(((sigmaXX - sigmaYY)/2).^2 + sigmaXY.^2);
    s1 = mean2D + radius;
    s2 = mean2D - radius;
    s3 = sigmaZZ;
    stacked = [s1(:), s2(:), s3(:)];
    principal = sort(stacked, 2, "descend");
    vonMises = sqrt(0.5*((principal(:, 1) - principal(:, 2)).^2 + ...
        (principal(:, 2) - principal(:, 3)).^2 + (principal(:, 3) - principal(:, 1)).^2));
    vonMises = reshape(vonMises, size(sigmaXX));
end
