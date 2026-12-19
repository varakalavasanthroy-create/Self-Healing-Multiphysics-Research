function deliveredVolume = deliveredVolumeForFront(frontPosition, cfg)
%DELIVEREDVOLUMEFORFRONT Volume of crack filled up to the given front position.
%   Called extrinsically by the Healing block.
    arguments
        frontPosition (1,1) double
        cfg (1,1) ProjectConfig = configFromBase()
    end
    transport = TransportModel(cfg);
    deliveredVolume = max(volumeOfLength(transport, max(frontPosition, cfg.crackFrontStart)), 0);
end
