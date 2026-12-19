function sensitivity=distributionShapeSensitivity(cfg,options)
%DISTRIBUTIONSHAPESENSITIVITY Explicit toolbox-free distribution comparison.
% Overrides only the phase-7 distribution helper in the isolated phase run.
    arguments
        cfg (1,1) ProjectConfig
        options.Samples (1,1) double {mustBeInteger,mustBePositive}=4e5
        options.Seed (1,1) double=4
    end
    generator=RandStream('threefry',Seed=options.Seed); n=options.Samples;
    meanValue=cfg.capsuleDiameter; cv=cfg.diameterCv;
    assert(cv>0,'shc:Distribution','Positive CV required for this comparison.');
    sigma=sqrt(log1p(cv^2)); mu=log(meanValue)-sigma^2/2;
    values={meanValue+meanValue*cv*randn(generator,n,1), ...
        exp(mu+sigma*randn(generator,n,1)), ...
        shcGammaSamples(generator,1/cv^2,meanValue*cv^2,n)};
    family=["normal";"lognormal";"gamma"]; average=zeros(3,1);
    p95=average;p99=average;p999=average;negativeFraction=average;
    for j=1:3
        v=values{j}; average(j)=mean(v);
        p95(j)=prctile(v,95);p99(j)=prctile(v,99);p999(j)=prctile(v,99.9);
        negativeFraction(j)=mean(v<0);
    end
    sensitivity=table(family,average,p95,p99,p999,negativeFraction, ...
        VariableNames={'family','mean','p95','p99','p999','negativeFraction'});
    spread=(max(p999)-min(p999))/min(p999);
    sensitivity.Properties.UserData=struct('p999Spread',spread, ...
        'note','Assigned distributions, not measured distributions. Portable gamma rejection sampler; no claim of matching gamrnd bit patterns.');
end
