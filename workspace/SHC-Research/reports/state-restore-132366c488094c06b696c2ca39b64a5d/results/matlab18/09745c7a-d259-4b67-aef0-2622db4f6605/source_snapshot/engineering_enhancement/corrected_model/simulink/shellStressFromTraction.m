function maxPrincipal = shellStressFromTraction(normalTraction, cfg)
%SHELLSTRESSFROMTRACTION Peak shell principal stress for a given surface traction.
%   Inverts the linear relation between the crack-plane stress and the outer
%   normal traction, then applies the exact scale-invariance reduction. Called
%   extrinsically by the ThreeRegionShellMechanics block.
    arguments
        normalTraction (1,1) double
        cfg (1,1) ProjectConfig = configFromBase()
    end
    if normalTraction == 0
        maxPrincipal = 0;
        return
    end
    referenceStress = 1e6;
    referenceTraction = outerTractionAmplitude(referenceStress, cfg);
    crackPlaneStress = normalTraction/referenceTraction*referenceStress;
    coefficient = shellStressCoefficient(cfg.shellThickness/cfg.capsuleOuterRadius, cfg);
    maxPrincipal = coefficient*crackPlaneStress;
end
