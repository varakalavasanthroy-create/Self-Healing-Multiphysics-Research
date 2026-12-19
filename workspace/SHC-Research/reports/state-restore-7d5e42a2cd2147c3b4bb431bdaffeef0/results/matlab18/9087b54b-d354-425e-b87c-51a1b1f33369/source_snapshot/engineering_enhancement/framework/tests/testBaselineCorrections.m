function tests = testBaselineCorrections
%TESTBASELINECORRECTIONS Independent tests for audited original-model repairs.
% Tests deliberately retain physical calibration gaps and skipped solver status.
    tests = functiontests(localfunctions);
end

function setupOnce(t)
    framework=fileparts(fileparts(mfilename('fullpath')));
    old=path; t.addTeardown(@path,old);
    addpath(genpath(fullfile(fileparts(framework),'corrected_model')));
end

function testAllSampleEstimatorAndSamplingThickness(t)
    n=1e12; H=4e-4; v=2e-14;
    t.verifyEqual(allSampleVolumePerArea(n,H,[0,0,v,v]),n*H*v/2,'RelTol',1e-14);
    % Doubling sampled thickness adds nonencounter zeros; delivery is invariant.
    a=allSampleVolumePerArea(n,H,[0,v]);
    b=allSampleVolumePerArea(n,2*H,[0,0,0,v]);
    t.verifyEqual(a,b,'RelTol',1e-14);
end

function testExactWeibullShellGeometry(t)
    c=ProjectConfig(); g=capsuleGeometry(c.capsuleDiameter,c.shellThickness);
    reference=integral(@(r)4*pi*r.^2,c.capsuleInnerRadius,c.capsuleOuterRadius);
    t.verifyEqual(g.weibullVolume,reference,'RelTol',1e-13);
    sigma=100e6; m=3; scaled=weibullSizeEffect(sigma,m,2*reference,reference);
    t.verifyEqual(weibullFailure(sigma,scaled,m),1-exp(-2),'AbsTol',1e-14);
end

function testCharacteristicStressIsNotDeterministicStrength(t)
    c=ProjectConfig();
    t.verifyEqual(weibullFailure(c.shellSigma0Nominal,c.shellSigma0Nominal,4),1-exp(-1),'AbsTol',1e-14);
    band=ruptureProbability(c.shellSigma0Nominal,c);
    t.verifyTrue(isnan(band.deterministicRupture));
    t.verifyEqual(band.deterministicStatus,"NOT_CALIBRATED");
    large=ruptureProbability(c.shellSigma0Nominal,c,ApplySizeEffect=true, ...
        StressedVolume=2*c.shellVolume,ReferenceVolume=c.shellVolume);
    t.verifyEqual(large.nominal,1-exp(-2),'AbsTol',1e-14);
end

function testReleaseMaximumIsMultiplicative(t)
    d=40e-6; w=3e-6; shape=2; eta=.4;
    ref=eta*(1-exp(-shape*w/(d/2)));
    t.verifyEqual(releaseFraction(w,d,Shape=shape,MaxFraction=eta),ref,'AbsTol',1e-15);
    t.verifyEqual(releaseFraction(0,d),0);
    t.verifyEqual(releaseVolumeForState(0,ProjectConfig()),0);
end

function testUnknownPhaseDoesNotBecomeUniversalSolid(t)
    [state,canFlow]=dcpdPhysicalState(280);
    t.verifyEqual(state,"UNKNOWN"); t.verifyFalse(canFlow);
    [state,canFlow]=dcpdPhysicalState(280,Grade="grade-specific test input",PhaseState="LIQUID");
    t.verifyEqual(state,"LIQUID"); t.verifyTrue(canFlow);
    [~,canFlow]=dcpdPhysicalState(310,Grade="grade-specific test input",PhaseState="SOLID");
    t.verifyFalse(canFlow); % Temperature alone cannot override the supplied phase evidence.
end

function testDerivedCODMatchesCrackFaceJump(t)
    c=ProjectConfig(); c.crackApertureMode="derived_plane_strain";
    r=[1e-4,3e-4]; G=c.matrixE/(2*(1+c.matrixNu));
    up=williamsCrackField(c.stressIntensity,r,pi,c.matrixNu,ShearModulus=G);
    down=williamsCrackField(c.stressIntensity,r,-pi,c.matrixNu,ShearModulus=G);
    t.verifyEqual(c.crackApertureScale*sqrt(r),up.uY-down.uY,'RelTol',1e-13);
    prescribed=26e-6/sqrt(5e-3); c.crackApertureScale=prescribed;
    t.verifyEqual(c.crackApertureMode,"prescribed_unvalidated");
    t.verifyEqual(c.crackApertureScale,prescribed);
end

function testCompleteConfigurationIdentity(t)
    c=ProjectConfig(); id=c.configId;
    names=["gelTime","temperature","diameterCv","rveSize","shellSigma0Nominal","crackMouthPosition"];
    for name=names
        changed=c; changed.(name)=1.01*changed.(name);
        t.verifyNotEqual(changed.configId,id);
    end
    changed=c; changed.crackApertureMode="derived_plane_strain";
    t.verifyNotEqual(changed.configId,id);
    t.verifyEqual(strlength(id),68); % CFG- plus SHA256
end

function testMissingEvidenceCannotBecomeGreen(t)
    pass=struct('quantity',"a",'reference',1,'observed',1,'tolerance',.01,'category',"VERIFICATION");
    missing=pass; missing.quantity="b"; missing.observed=NaN;
    g=goGate("mixed",[pass,missing]);
    t.verifyEqual(g.status,"INCOMPLETE");
    t.verifyEqual(g.table.verdict,["GREEN";"NOT EXECUTED"]);
    missing.observed=Inf; g=goGate("nonfinite",[pass,missing]);
    t.verifyNotEqual(g.status,"GREEN");
end

function testVolumetricFluxIndependentResistance(t)
    c=ProjectConfig(); tr=TransportModel(c); L=1.4*c.crackFrontStart;
    resistance=12*c.fluidViscosity*integral(@(x)1./(c.crackApertureScale*sqrt(x)).^3,c.crackFrontStart,L);
    pressure=2*c.fluidSurfaceTension*cosd(c.fluidContactAngleDeg)/(c.crackApertureScale*sqrt(L));
    ref=c.crackDepth*pressure/resistance;
    t.verifyEqual(tr.flowRate(L),ref,'RelTol',1e-11);
    wider=TransportModel(c,Depth=2*c.crackDepth);
    t.verifyEqual(wider.flowRate(L),2*tr.flowRate(L),'RelTol',1e-14);
    t.verifyEqual(tr.flowRatePerWidth(L)*tr.depth,tr.flowRate(L),'RelTol',1e-14);
end

function testIndependentFluxLedgerAndTimeGate(t)
    c=ProjectConfig(); tr=TransportModel(c);
    [~,~,ledger]=run(tr,Steps=200);
    t.verifyTrue(ledger.conserved);
    t.verifyEqual(ledger.fluxIntegratedVolume,c.coreVolume,'RelTol',1e-7);
    t.verifyLessThan(ledger.relativeResidual,1e-7);
    limit=.2*ledger.finalTime;
    [~,~,early]=run(tr,Steps=200,GelTime=limit,EndLength=c.crackMouthPosition);
    t.verifyEqual(early.stopReason,"GELLED");
    t.verifyEqual(tr.exactTime(early.finalLength),limit,'RelTol',1e-7);
    t.verifyLessThan(early.releasedVolume,ledger.releasedVolume);
end

function testSampledModulusReachesDirectSolver(t)
    c=ProjectConfig(); reg=uncertaintyRegister();
    active=["shellSigma0","shellWeibullM","shellThickness","capsuleDiameter","shellE", ...
        "matrixE","crackApertureScale","fluidViscosity","fluidSurfaceTension","fluidContactAngleDeg"];
    reg=reg(ismember(reg.name,active),:); x=zeros(1,height(reg));
    for j=1:height(reg)
        if reg.name(j)=="shellSigma0", x(j)=c.shellSigma0Nominal;
        elseif reg.name(j)=="shellWeibullM", x(j)=c.shellWeibullMNominal;
        else, x(j)=c.(reg.name(j)); end
    end
    a=uncertaintyQuantityOfInterest(x,reg,c);
    x(reg.name=="shellE")=1.2*c.shellE;
    b=uncertaintyQuantityOfInterest(x,reg,c); local=c; local.shellE=1.2*c.shellE;
    direct=crackTipShellStress(local,NTheta=181,NRadial=21);
    t.verifyEqual(b(3),direct.maxPrincipal/1e6,'RelTol',1e-13);
    t.verifyGreaterThan(abs(b(3)-a(3)),1e-3);
end

function testInvalidDesignIsRejectedWithoutClipping(t)
    c=ProjectConfig(); d=20e-6; h=.23*d;
    t.verifyError(@()designObjective([d,h,c.numberDensity],c),'SHM:guardFailed');
    [~,m]=designObjective([d,.2*d,c.numberDensity],c);
    t.verifyEqual(m.thickness,.2*d);
end

function testCoefficientCacheIncludesRequestedGridAndVerification(t)
    c=ProjectConfig();
    [~,a]=shellStressCoefficient(.1,c,GridPoints=3,NTheta=41,NRadial=7,Verify=false);
    [~,b]=shellStressCoefficient(.1,c,GridPoints=3,NTheta=45,NRadial=9,Verify=true);
    t.verifyEqual(a.nTheta,41); t.verifyEqual(b.nTheta,45);
    t.verifyEqual(b.nRadial,9); t.verifyTrue(b.verificationRequested);
    t.verifyTrue(isfinite(b.maxInterpolationError));
end

function testPhysicalReleaseAndFixedTargetCoverage(t)
    c=ProjectConfig(); c.nTheta=181; c.nRadial=21; c.transportSteps=200;
    intact=runSelfHealingDigitalTwin(c,RunPopulation=false);
    t.verifyEqual(intact.release.volume,0); t.verifyEqual(intact.transport.ledger.releasedVolume,0);
    t.verifyFalse(intact.rupture.deterministic.evaluated);
    released=runSelfHealingDigitalTwin(c,RunPopulation=false,Ruptured=true);
    expectedTarget=c.crackDepth*integral(@(x)c.crackApertureScale*sqrt(x),c.crackFrontStart,c.crackMouthPosition);
    t.verifyEqual(released.healing.coverage.crackVolume,expectedTarget,'RelTol',1e-13);
    t.verifyGreaterThan(released.healing.coverage.fraction,0);
    t.verifyLessThan(released.healing.coverage.fraction,1);
end

function testFrozenUnchangedModeIElasticityAndSuppliedTransport(t)
    c=ProjectConfig(); bench=regressionBenchmarks();
    shell=crackTipShellStress(c); remote=crackTipShellStress(c,Loading="remote");
    t.verifyEqual(shell.maxPrincipal/1e6,bench.sigma1CrackTipMPa,'RelTol',bench.relativeTolerance);
    t.verifyEqual(remote.maxPrincipal/1e6,bench.sigma1RemoteMPa,'RelTol',bench.relativeTolerance);
    tr=TransportModel(c); fill=tr.lengthOfVolume(tr.availableVolume)-tr.frontStart;
    t.verifyEqual(fill/c.capsuleDiameter,bench.fillLengthOverD,'RelTol',bench.relativeTolerance);
end
