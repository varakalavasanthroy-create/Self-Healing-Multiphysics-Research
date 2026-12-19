function out=cureHistory(c,temperatureK,timeEnd)
%CUREHISTORY Isothermal Kamal-type conversion, continuing BEYOND flow gelation.
% Inputs c: A1,A2 in s^-1; E1,E2 in J/mol; m,n dimensionless; alpha0.
% Coefficients are user-supplied. No chemistry or catalyst model is implied.
    fields={'A1','A2','E1','E2','m','n','alpha0'};
    assert(all(isfield(c,fields)),'Enhancement:Inputs','Missing cure fields.');
    for j=1:numel(fields)
        v=c.(fields{j});
        assert(isnumeric(v)&&isreal(v)&&isscalar(v)&&isfinite(v)&&v>=0, ...
            'Enhancement:Inputs','Invalid cure field.');
    end
    assert(c.alpha0<1&&c.n>0&&isscalar(temperatureK)&&isfinite(temperatureK)&& ...
        temperatureK>0&&isscalar(timeEnd)&&isfinite(timeEnd)&&timeEnd>0, ...
        'Enhancement:Inputs','Invalid temperature, time or initial conversion.');
    R=8.31446261815324;
    k1=c.A1*exp(-c.E1/(R*temperatureK)); k2=c.A2*exp(-c.E2/(R*temperatureK));
    rate=@(~,a)(k1+k2*max(min(a,1),0).^c.m).*max(1-a,0).^c.n;
    [time,alpha]=ode15s(rate,[0,timeEnd],c.alpha0, ...
        odeset('RelTol',1e-8,'AbsTol',1e-10,'NonNegative',1,'MaxStep',timeEnd/200));
    out.time=time; out.conversion=min(max(alpha,0),1);
    out.note='Chemical conversion continues after gel; diffusion/vitrification and catalyst transport are excluded. Parameters require chemical-system calibration.';
end
