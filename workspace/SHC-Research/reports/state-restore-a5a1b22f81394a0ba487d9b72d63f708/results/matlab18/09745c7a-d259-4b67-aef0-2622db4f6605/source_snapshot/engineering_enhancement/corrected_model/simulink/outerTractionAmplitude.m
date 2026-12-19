function normalTraction = outerTractionAmplitude(crackPlaneStress, cfg)
%OUTERTRACTIONAMPLITUDE Mean normal traction on the capsule surface for a given p.
%   Called extrinsically by the OuterSurfaceTraction MATLAB Function block so
%   that the Simulink model evaluates the verified three-region field rather
%   than a reimplementation of it.
    arguments
        crackPlaneStress (1,1) double
        cfg (1,1) ProjectConfig = configFromBase()
    end
    if crackPlaneStress == 0
        normalTraction = 0;
        return
    end
    nu = cfg.matrixNu;
    deviatoric = (4*nu - 2)/3*crackPlaneStress;
    meanStress = (2 + 2*nu)/3*crackPlaneStress;
    hydrostatic = solveThreeRegionHydrostatic(meanStress, cfg);
    normalTraction = hydrostatic.C0;
end
