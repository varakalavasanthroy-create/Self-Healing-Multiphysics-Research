function result = crackTipShellStress(cfg, options)
%CRACKTIPSHELLSTRESS Peak shell stress for a capsule at the crack-tip standoff.
%   RESULT = CRACKTIPSHELLSTRESS(CFG) evaluates the Mode-I crack-plane state at
%   the capsule distance, feeds its hydrostatic and deviatoric parts into the
%   exact three-region solution and returns the peak shell principal stress.
%
%   RESULT = CRACKTIPSHELLSTRESS(CFG, Loading="remote") does the same for the
%   uniform remote-tension load case.
    arguments
        cfg (1,1) ProjectConfig = ProjectConfig()
        options.Loading (1,1) string {mustBeMember(options.Loading, ...
            ["crack tip", "remote"])} = "crack tip"
        options.DistanceOverD (1,1) double {mustBePositive} = cfg.capsuleDistanceOverD
        options.NTheta (1,1) double = cfg.nTheta
        options.NRadial (1,1) double = cfg.nRadial
        options.Core (1,1) string {mustBeMember(options.Core, ["liquid", "elastic"])} = "liquid"
    end
    state = crackTipStressState(cfg, Loading=options.Loading, ...
        DistanceOverD=options.DistanceOverD);
    result = threeRegionShellField(state.deviatoricAmplitude, state.sigmaM, cfg, ...
        NTheta=options.NTheta, NRadial=options.NRadial, Core=options.Core);
    result.loading = options.Loading;
    result.farFieldState = state;
end
