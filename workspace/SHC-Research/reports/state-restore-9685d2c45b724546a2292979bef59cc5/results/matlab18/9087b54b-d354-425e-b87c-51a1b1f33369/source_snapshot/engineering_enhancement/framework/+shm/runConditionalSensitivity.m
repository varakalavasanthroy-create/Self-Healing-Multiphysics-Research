function out=runConditionalSensitivity(outputDirectory,cfg)
%RUNCONDITIONALSENSITIVITY 20-input OAT study, explicitly conditional/synthetic.
% Uses a fixed Mode-I/II/III loading mix and uniform-remote capsule model.
% Strength distributions and all kinetic/neck/recovery values are uncalibrated.
% Separate responses prevent reservoir-limited extent being mistaken for rate.
    p=struct('radius',cfg.capsuleOuterRadius,'thickness',cfg.shellThickness, ...
        'shellE',cfg.shellE,'tensileStrength',80e6,'sigma0',cfg.shellSigma0Nominal, ...
        'weibullM',cfg.shellWeibullMNominal,'numberDensity',cfg.numberDensity, ...
        'distance',cfg.crackTipDistance,'KI',cfg.stressIntensity,'KII',.2e6,'KIII',.1e6, ...
        'apertureMultiplier',1,'viscosity',.008,'surfaceTension',.032,'contactAngle',25, ...
        'neckRadius',2e-6,'catalystActive',1,'temperature',298.15,'networkGel',.7,'bondedFraction',.5);
    names=string(fieldnames(p));
    responseNames=["sampledPeakTensile_Pa","assumedRankineRatioFromSampledPeak","assumedWeibullPf", ...
        "expectedConditionalSupplyPerArea_m","flowStopTime_s","fillingFraction", ...
        "ROMPConversion","networkIndex","etaGI","etaGII","etaGIII"];
    [polar,azimuth]=ndgrid(linspace(0,pi,73),(0:71)*2*pi/72);
    peakNormals=[sin(polar(:)).*cos(azimuth(:)),sin(polar(:)).*sin(azimuth(:)),cos(polar(:))];
    out=shm.validation.localSensitivity(@responses,p,names,responseNames,.05);
    elasticity=array2table(out.elasticity,'VariableNames',cellstr(responseNames));
    elasticity=addvars(elasticity,names,'Before',1,'NewVariableNames','parameter');
    writetable(elasticity,fullfile(outputDirectory,'conditional_sensitivity_elasticities.csv'));
    write=struct('parameters',p,'baselineResponses',out.baseline,'responseNames',responseNames, ...
        'fractionalStep',out.fraction,'scope',out.scope, ...
        'peakSearch',struct('polarNodes',73,'azimuthNodes',72, ...
            'radialSamples','inner/outer surfaces plus interior volume nodes', ...
            'status','Sampled maximum, not a proven global extremum'), ...
        'limitations','20 assumed input OAT, no posterior uncertainty or global ranking; catalyst/network/healing coefficients synthetic. Gel-time sensitivity enters through the separate networkGel constitutive threshold, not a universal fitted time.');
    fid=fopen(fullfile(outputDirectory,'sensitivity_assumptions.json'),'w');
    assert(fid>=0,'shm:Output','Cannot write sensitivity assumptions.');
    cleanup=onCleanup(@()fclose(fid)); fprintf(fid,'%s',jsonencode(write,PrettyPrint=true));

    function y=responses(v)
        c=cfg; c.capsuleDiameter=2*v.radius; c.shellThickness=v.thickness; c.shellE=v.shellE;
        q=shm.mechanics.shellQuadrature(c.capsuleInnerRadius,c.capsuleOuterRadius,2,6,12);
        remote=shm.mechanics.mixedModeField([v.KI,v.KII,v.KIII],v.distance,0,c.matrixE,c.matrixNu);
        f=shm.mechanics.threeRegionCapsule(remote.stress(:,:,1),q.points,c,Interfaces=false);
        % Peak/Rankine sampling includes boundaries. Weibull still integrates
        % ONLY the original interior field and its physical volume weights.
        peakPoints=[q.points;c.capsuleInnerRadius*peakNormals;c.capsuleOuterRadius*peakNormals];
        peak=shm.mechanics.threeRegionCapsule(remote.stress(:,:,1),peakPoints,c,Interfaces=false);
        w=shm.damage.volumetricWeibull(f.stress,q.weights,v.sigma0,v.weibullM,cfg.shellVolume);
        [flow,cure,recovery]=syntheticInputs();
        flow.x=linspace(c.crackFrontStart,c.crackMouthPosition,51)';
        gap=8*(1-c.matrixNu^2)*v.KI/c.matrixE*sqrt(flow.x/(2*pi))*v.apertureMultiplier;
        flow.gap=gap; flow.width=c.crackDepth; flow.availableVolume=c.coreVolume;
        flow.inletResistanceGeometry=shm.transport.ruptureNeckResistance(v.thickness,v.neckRadius);
        flow.gamma=v.surfaceTension; flow.thetaDeg=v.contactAngle; flow.timeEnd=.05;
        cure.muReference=v.viscosity; cure.viscosityActivationEnergy=20000;
        cure.Apropagation=100; cure.Anetwork=100; cure.viscosityExponent=2;
        cure.active0=v.catalystActive; cure.temperature0=v.temperature; cure.ambientTemperature=v.temperature;
        cure.networkGel=v.networkGel;
        tr=shm.transport.finiteReservoir(flow,cure);
        rec=shm.healing.modeDependentRecovery(tr.chemistry.network(end),v.bondedFraction,1,recovery);
        % Ideal monodisperse core-breach band: n*2a*Vcore*Pf. No second
        % encounter probability and no finite-sampling uncertainty implied.
        supply=v.numberDensity*2*c.capsuleInnerRadius*c.coreVolume*w.probability;
        y=[peak.peakTensile,peak.peakTensile/v.tensileStrength,w.probability,supply, ...
            tr.flowStopTime,tr.fillingFraction,tr.chemistry.alpha(end), ...
            tr.chemistry.network(end),rec.etaG];
    end
end
