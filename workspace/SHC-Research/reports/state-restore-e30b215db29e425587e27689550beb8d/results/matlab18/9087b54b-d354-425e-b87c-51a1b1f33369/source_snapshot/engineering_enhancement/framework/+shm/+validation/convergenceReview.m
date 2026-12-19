function out=convergenceReview(scale,observable,tolerance,reference)
%CONVERGENCEREVIEW Review supplied >=3 discretization levels, not create data.
% scale positive decreasing; observable scalar per actual run; tolerance rel.
% Reports finest change, and Richardson order only for geometric monotone
% sequences. Caller must provide provenance of runs; this is not FEA validation.
    if nargin<4, reference=NaN; end
    scale=scale(:); observable=observable(:);
    assert(numel(scale)>=3&&numel(scale)==numel(observable)&&all(isfinite(scale))&& ...
        all(scale>0)&&all(diff(scale)<0)&&all(isfinite(observable)), ...
        'shm:ConvergenceInput','At least three ordered actual results required.');
    validateattributes(tolerance,{'double'},{'real','scalar','finite','positive'});
    denom=max(abs(observable(1:end-1)),realmin);
    out.relativeChange=[NaN;abs(diff(observable))./denom];
    out.finestRelativeChange=out.relativeChange(end);
    out.converged=out.finestRelativeChange<=tolerance;
    out.observedOrder=NaN; out.richardsonLimit=NaN;
    h=scale(end-2:end); f=observable(end-2:end); ratios=h(1:2)./h(2:3);
    if abs(ratios(1)-ratios(2))<1e-8*ratios(1)&&prod(diff(f))>0
        order=log(abs((f(1)-f(2))/(f(2)-f(3))))/log(ratios(1));
        if isfinite(order)&&order>0
            out.observedOrder=order;
            out.richardsonLimit=f(3)+(f(3)-f(2))/(ratios(1)^order-1);
        end
    end
    out.referenceRelativeError=NaN;
    if isfinite(reference)&&reference~=0
        out.referenceRelativeError=abs(observable(end)-reference)/abs(reference);
    end
    out.note='Observable-specific discretization evidence only; parameter uncertainty and physical validity separate';
end
