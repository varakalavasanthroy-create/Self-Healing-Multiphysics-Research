function out=localSensitivity(model,parameters,names,responseNames,fraction)
%LOCALSENSITIVITY Central OAT derivatives for explicitly supplied assumptions.
% model(struct)->row response vector; all selected scalar parameters positive.
% Fraction is a declared numerical step, not a statistical confidence level.
% Elasticity=(p/y)*dy/dp is undefined (NaN) for zero baseline responses.
    assert(isa(model,'function_handle')&&isstruct(parameters),'shm:SensitivityInput','Model/parameters required.');
    names=string(names(:)); responseNames=string(responseNames(:));
    assert(isscalar(fraction)&&isfinite(fraction)&&fraction>0&&fraction<1, ...
        'shm:SensitivityInput','Central fractional step must be 0..1.');
    y0=model(parameters); y0=y0(:)';
    assert(numel(y0)==numel(responseNames)&&all(isfinite(y0)),'shm:SensitivityInput','Invalid baseline responses.');
    jac=zeros(numel(names),numel(y0)); low=jac; high=jac; elastic=nan(size(jac));
    for j=1:numel(names)
        value=parameters.(names(j));
        validateattributes(value,{'double'},{'real','scalar','finite','positive'});
        a=parameters; b=parameters;
        a.(names(j))=value*(1-fraction); b.(names(j))=value*(1+fraction);
        low(j,:)=model(a); high(j,:)=model(b);
        assert(all(isfinite(low(j,:)))&&all(isfinite(high(j,:))), ...
            'shm:SensitivityInput','Perturbation produced invalid response.');
        jac(j,:)=(high(j,:)-low(j,:))/(2*fraction*value);
        nz=y0~=0; elastic(j,nz)=jac(j,nz)*value./y0(nz);
    end
    out.parameters=names; out.responseNames=responseNames; out.baseline=y0;
    out.jacobian=jac; out.elasticity=elastic; out.low=low; out.high=high; out.fraction=fraction;
    out.scope='Local conditional OAT sensitivity, not global Sobol, uncertainty calibration, or a universal ranking';
end
