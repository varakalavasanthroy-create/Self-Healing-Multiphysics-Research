function result=phase11PlanningStudy()
%PHASE11PLANNINGSTUDY Idealized complete-data Fisher/normal planning ONLY.
% No pilot-supported N is selected. No target strength or shape is fitted.
% eta=log(sigma0/1 Pa), kappa=log(m); m=4 is an ASSUMED planning fixture.
% Assumes independent identical uniform-stress complete failure observations,
% no censoring, competing risk, batch effect, stress/geometry measurement error.
    shape=4; eulerGamma=.5772156649015328606; z95=1.959963984540054;
    I=[shape^2,shape*(eulerGamma-1); ...
        shape*(eulerGamma-1),pi^2/6+(1-eulerGamma)^2];
    assert(all(eig(I)>0),'phase11:Information','Information must be positive definite.');
    N=[20;40;80;160;320];shapeUpper=zeros(size(N));scaleUpper=shapeUpper;power20=shapeUpper;
    for j=1:numel(N)
        covariance=inv(I)/N(j);
        shapeUpper(j)=expm1(z95*sqrt(covariance(2,2)));
        scaleUpper(j)=expm1(z95*sqrt(covariance(1,1)));
        delta=log(1.2)/sqrt(2*covariance(1,1));
        normalCDF=@(x).5*erfc(-x/sqrt(2));
        power20(j)=1-normalCDF(z95-delta)+normalCDF(-z95-delta);
    end
    result=struct('status','ILLUSTRATIVE_PLANNING_NOT_TARGET_SAMPLE_SIZE', ...
        'informationPerIndependentFailure',I,'assumedShape',shape, ...
        'table',table(N,shapeUpper,scaleUpper,power20,VariableNames={ ...
            'capsulesPerGroup','shapeUpper95RelativeWidth','scaleUpper95RelativeWidth','twoGroup20pctScaleEffectApproxPower'}), ...
        'selectedCapsuleCount',[],'targetPrecisionAndEffect','UNSET', ...
        'pilotStatus','NO_TARGET_PILOT','provenance','SYNTHETIC_PLANNING_FIXTURE', ...
        'limitation','Complete-data asymptotic illustration. Real counts require pilot-supported censoring, batch/error simulation and predeclared criteria.');
end
