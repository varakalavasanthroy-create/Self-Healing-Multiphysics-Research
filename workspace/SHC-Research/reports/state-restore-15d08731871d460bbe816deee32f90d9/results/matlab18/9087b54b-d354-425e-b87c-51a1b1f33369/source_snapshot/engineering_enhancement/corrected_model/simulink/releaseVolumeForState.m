function releasedVolume = releaseVolumeForState(ruptured, cfg)
%RELEASEVOLUMEFORSTATE Evacuated volume once the shell has ruptured.
%   Called extrinsically by the Release block.
    arguments
        ruptured (1,1) double
        cfg (1,1) ProjectConfig = configFromBase()
    end
    if ruptured <= 0
        releasedVolume = 0;
        return
    end
    aperture = cfg.crackApertureScale*sqrt(cfg.crackFrontStart);
    releasedVolume = releaseFraction(aperture, cfg.capsuleDiameter)*cfg.coreVolume;
end
