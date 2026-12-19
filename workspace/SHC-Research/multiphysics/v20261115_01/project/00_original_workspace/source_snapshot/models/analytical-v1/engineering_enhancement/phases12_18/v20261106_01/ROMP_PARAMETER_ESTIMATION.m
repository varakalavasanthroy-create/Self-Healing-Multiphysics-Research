function out=ROMP_PARAMETER_ESTIMATION(data)
%ROMP_PARAMETER_ESTIMATION Restricted IDENTIFIABLE effective-rate subcase.
% Existing law with n=1, constant activity/T, zero alpha0/beta0 and no delay.
% Fits a=kp*ca and b=kx*ca [1/s]; never catalyst concentration or intrinsic kp.
% data: time_s,alpha,network,alphaStd,networkStd,temperature_K,role,
% constantActivityAssumption,provenance. Uncertainties are standard and >0.
    need={'time_s','alpha','network','alphaStd','networkStd','temperature_K', ...
        'role','constantActivityAssumption','provenance'};
    assert(all(isfield(data,need)),'rd:ROMPInput','Restricted subcase inputs required.');
    assert(string(data.role)=="calibration",'rd:HeldOut','Do not fit held-out observations.');
    assert(islogical(data.constantActivityAssumption)&&isscalar(data.constantActivityAssumption)&&data.constantActivityAssumption, ...
        'rd:Identifiability','This subcase requires an explicit constant-activity assumption/evidence.');
    assert(any(string(data.provenance)==["SYNTHETIC_TEST_ONLY","IMPORTED_REAL"]),'rd:Provenance','Declare provenance.');
    time=data.time_s(:);alpha=data.alpha(:);beta=data.network(:);T=data.temperature_K(:);
    validateattributes(time,{'double'},{'real','finite','nonnegative','vector'});
    assert(all(diff(time)>0),'rd:Time','Time must increase strictly.');
    assert(numel(time)>=4&&time(1)==0&&numel(alpha)==numel(time)&&numel(beta)==numel(time), ...
        'rd:ROMPInput','At least four matched times starting at zero required.');
    assert(isreal(alpha)&&isreal(beta)&&all(isfinite(alpha))&&all(isfinite(beta))&&all(alpha>=0&alpha<=1)&&all(beta>=0&beta<=alpha), ...
        'rd:ROMPInput','Conversion/network must satisfy 0<=beta<=alpha<=1.');
    assert(alpha(1)==0&&beta(1)==0&&all(isfinite(T))&&all(T>0)&&max(T)-min(T)<1e-8, ...
        'rd:ROMPSubcase','Nonzero initial state or nonisothermal data need a separately identified full model.');
    sa=data.alphaStd;sb=data.networkStd;
    validateattributes(sa,{'double'},{'real','finite','scalar','positive'});
    validateattributes(sb,{'double'},{'real','finite','scalar','positive'});
    span=time(end);start=log([1/span,1/span]);
    [z,val,flag]=fminsearch(@loss,start,optimset('Display','off','MaxIter',2000,'MaxFunEvals',5000,'TolX',1e-9,'TolFun',1e-9));
    assert(flag>0&&isfinite(val),'rd:ROMPFit','Effective-rate trial fit failed.');
    [a,b]=history(z);jac=zeros(2*numel(time),2);step=1e-5;
    for j=1:2
        lo=z;hi=z;lo(j)=lo(j)-step;hi(j)=hi(j)+step;
        [al,bl]=history(lo);[ah,bh]=history(hi);
        jac(:,j)=[(ah-al)/sa;(bh-bl)/sb]/(2*step);
    end
    singular=svd(jac);ratio=singular(end)/singular(1);
    out=struct('propagationEffective_s_inv',exp(z(1)),'networkEffective_s_inv',exp(z(2)), ...
        'alpha',a,'network',b,'weightedSSE',val,'singularValues',singular, ...
        'localSingularRatio',ratio,'intrinsicKp','NOT_IDENTIFIED_SEPARATELY_FROM_ACTIVE_CONCENTRATION', ...
        'status','CONDITIONAL_EFFECTIVE_RATE_FIT','provenance',data.provenance, ...
        'targetValidation','NOT_ESTABLISHED','parameterIntervals','NOT_COMPUTED: batch-aware inference required');
    function v=loss(q)
        if any(~isfinite(q))||any(abs(q)>50),v=1e100;return;end
        [aa,bb]=history(q);v=sum(((aa-alpha)/sa).^2+((bb-beta)/sb).^2);
        if ~isfinite(v),v=1e100;end
    end
    function [aa,bb]=history(q)
        k=exp(q(1));l=exp(q(2));aa=-expm1(-k*time);
        if abs(k-l)<=1e-6*max(k,l)
            c=(k+l)/2;bb=1-exp(-c*time).*(1+c*time);
        else
            bb=1-(l*exp(-k*time)-k*exp(-l*time))/(l-k);
        end
        bb=max(bb,0); % Roundoff cleanup of zero-start analytic expression.
    end
end
