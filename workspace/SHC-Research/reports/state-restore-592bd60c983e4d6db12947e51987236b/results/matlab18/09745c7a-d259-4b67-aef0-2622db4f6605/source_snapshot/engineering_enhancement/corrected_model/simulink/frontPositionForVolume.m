function frontPosition = frontPositionForVolume(remainingVolume, cfg)
%FRONTPOSITIONFORVOLUME Front position corresponding to the volume already released.
%   Called extrinsically by the TaperedCrackTransport block.
    arguments
        remainingVolume (1,1) double
        cfg (1,1) ProjectConfig = configFromBase()
    end
    releasedVolume = max(cfg.coreVolume - remainingVolume, 0);
    transport = TransportModel(cfg);
    frontPosition = lengthOfVolume(transport, releasedVolume);
end
