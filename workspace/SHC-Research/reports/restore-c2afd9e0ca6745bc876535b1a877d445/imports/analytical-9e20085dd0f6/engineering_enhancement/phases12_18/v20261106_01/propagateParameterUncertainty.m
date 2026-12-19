function out=propagateParameterUncertainty(model,meanVector,covariance,N,seed)
%PROPAGATEPARAMETERUNCERTAINTY Explicit Gaussian-coordinate Monte Carlo.
% Mean/covariance must share parameter coordinates and units. Use log
% coordinates for positive variables. This is not automatically a posterior.
% Failed draws are retained as failures, never silently resampled/clipped.
    validateattributes(meanVector,{'double'},{'real','finite','vector'});
    p=numel(meanVector);validateattributes(covariance,{'double'},{'real','finite','size',[p,p]});
    validateattributes(N,{'double'},{'integer','scalar','>=',2});
    assert(isa(model,'function_handle')&&norm(covariance-covariance.','fro')<1e-12*max(norm(covariance,'fro'),realmin), ...
        'rd:Covariance','Symmetric coordinate covariance required.');
    [vectors,values]=eig(covariance,'vector');
    assert(all(values>=-1e-12*max(max(abs(values)),realmin)),'rd:Covariance','Covariance must be PSD.');
    before=rng;c=onCleanup(@()rng(before));rng(seed,'twister');
    draws=randn(N,p)*(vectors*diag(sqrt(max(values,0)))).'+meanVector(:).';
    predictions=nan(N,1);errors=strings(N,1);
    for j=1:N
        try
            value=model(draws(j,:));
            assert(isscalar(value)&&isreal(value)&&isfinite(value),'rd:Prediction','Finite scalar required.');
            predictions(j)=value;
        catch problem
            errors(j)=string(problem.identifier);
        end
    end
    good=isfinite(predictions);
    out=struct('draws',draws,'predictions',predictions,'failed',~good,'errors',errors, ...
        'failureFraction',mean(~good),'seed',seed,'distribution','ASSIGNED_GAUSSIAN_COORDINATES', ...
        'status','UNCERTAINTY_PROPAGATION_NOT_TARGET_POSTERIOR');
    out.mean=NaN;out.variance=NaN;out.interval95=[NaN NaN];
    if all(good)
        sorted=sort(predictions);out.mean=mean(predictions);out.variance=var(predictions);
        out.interval95=interp1(linspace(0,1,N),sorted,[.025,.975]);
    end
    % With failed draws, do not report a misleading success-conditioned interval.
end
