function tests=testPhase11Weibull
    tests=functiontests(localfunctions);
end
function setupOnce(t)
    before=path;t.addTeardown(@path,before);addpath(fileparts(mfilename('fullpath')));
end
function data=fixture(kinds,lo,hi,stress,weights)
    N=numel(lo);ids="capsule_"+string((1:N)');
    tab=table(ids,string(kinds(:)),lo(:),hi(:),ones(N,1), ...
        repmat({stress},N,1),repmat({weights},N,1), ...
        'VariableNames',{'capsule_id','event','loadLower_N','loadUpper_N','referenceLoad_N','referenceStress_Pa','volumeWeights_m3'});
    data=struct('observations',tab,'provenance','SYNTHETIC_TEST_ONLY','role','calibration');
end
function testExactRightIntervalClosedForms(t)
    d=fixture(["exact","right","interval"],[2,3,1],[2,Inf,2],1e6,2e-15);
    o=WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=1e-15,InitialScalePa=2e6,InitialShape=2,Fit=false);
    H=@(F)2*(F/2)^2;
    expected=[log(2)+log(H(2))-log(2)-H(2);-H(3);-H(1)+log(-expm1(-(H(2)-H(1))))];
    t.verifyEqual(o.logContributions,expected,'AbsTol',1e-12);
end
function testNonuniformVolumeQuadrature(t)
    d=fixture("right",2,Inf,[1e6;2e6],[1e-15;3e-15]);
    o=WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=2e-15,InitialScalePa=4e6,InitialShape=3,Fit=false);
    t.verifyEqual(o.logLikelihood,-(.5*(.5)^3+1.5),'AbsTol',1e-12);
end
function testRareIntervalAvoidsSubtractiveCancellation(t)
    d=fixture("interval",1,1.001,1e-10,1e-15);
    o=WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=1e-15,InitialScalePa=1e6,InitialShape=4,Fit=false);
    expected=4*log(1e-16)+log(expm1(4*log(1.001)));
    t.verifyEqual(o.logLikelihood,expected,'AbsTol',1e-10);
end
function testHeldOutAndIncompleteRealInputRejected(t)
    d=fixture("right",1,Inf,1e6,1e-15);d.role='held_out';
    t.verifyError(@()WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=1e-15,InitialScalePa=1e6,InitialShape=4,Fit=false),'phase11:HeldOut');
    d.role='calibration';d.provenance='IMPORTED_REAL';
    t.verifyError(@()WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=1e-15,InitialScalePa=1e6,InitialShape=4,Fit=false),'phase11:Evidence');
end
function testAllCensoredFitRejected(t)
    d=fixture(["right","right"],[1,2],[Inf,Inf],1e6,1e-15);
    t.verifyError(@()WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=1e-15,InitialScalePa=1e6,InitialShape=4),'phase11:Identifiability');
end
function testSyntheticFitRecoversDeterministicQuantileFixture(t)
    N=240;F=120*(-log(1-((1:N)'-.5)/N)).^.25;
    d=fixture(repmat("exact",N,1),F,F,1e6,1e-15);
    o=WEIBULL_PARAMETER_ESTIMATION(d,ReferenceVolume_m3=1e-15,InitialScalePa=100e6,InitialShape=3);
    t.verifyEqual(o.sigma0_Pa,120e6,'RelTol',.02);t.verifyEqual(o.m,4,'RelTol',.03);
    t.verifyGreaterThanOrEqual(o.logLikelihood,o.initialLogLikelihood);
    t.verifyEqual(o.status,"SYNTHETIC_SOFTWARE_VERIFICATION");
end
