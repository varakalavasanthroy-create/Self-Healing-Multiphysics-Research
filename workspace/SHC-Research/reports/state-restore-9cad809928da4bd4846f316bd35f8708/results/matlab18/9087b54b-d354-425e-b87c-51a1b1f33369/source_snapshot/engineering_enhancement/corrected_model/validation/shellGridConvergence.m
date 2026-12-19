function convergence = shellGridConvergence(cfg, options)
%SHELLGRIDCONVERGENCE Grid refinement of the shell stress evaluation.
%   CONVERGENCE = SHELLGRIDCONVERGENCE(CFG) refines the angular and radial
%   sampling used to locate the peak shell principal stress and reports how the
%   peak value and its location settle.
%
%   This is the MATLAB analogue of a mesh convergence study. The three-region
%   solution itself is exact and carries no discretisation error; what is being
%   refined here is only the search grid on which the peak is located, so the
%   error being measured is a sampling error, not a solution error. That
%   distinction is stated rather than left for the reader to infer.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.ThetaCounts (1,:) double = [91, 181, 361, 721, 1441]
        options.RadialCounts (1,:) double = [6, 11, 21, 41, 81]
    end
    guardRequire(numel(options.ThetaCounts) == numel(options.RadialCounts), ...
        "shellGridConvergence: theta and radial ladders must have the same length");
    levels = numel(options.ThetaCounts);
    nTheta = options.ThetaCounts(:);
    nRadial = options.RadialCounts(:);
    pointCount = nTheta.*nRadial;
    peakStress = zeros(levels, 1);
    peakThetaDeg = zeros(levels, 1);
    peakRadiusOverOuter = zeros(levels, 1);
    for i = 1:levels
        result = crackTipShellStress(cfg, NTheta=nTheta(i), NRadial=nRadial(i));
        peakStress(i) = result.maxPrincipal;
        peakThetaDeg(i) = result.peakThetaDeg;
        peakRadiusOverOuter(i) = result.peakRadiusOverOuter;
    end
    relativeChange = [NaN; abs(diff(peakStress))./peakStress(1:end - 1)];
    convergence = table(nTheta, nRadial, pointCount, peakStress, peakThetaDeg, ...
        peakRadiusOverOuter, relativeChange);
    convergence.Properties.UserData = struct( ...
        "finestChange", relativeChange(end), ...
        "converged", relativeChange(end) < 1e-6, ...
        "note", "Refines the peak-search grid only. The three-region solution is exact, " + ...
            "so this measures sampling error, not solution error.");
end
