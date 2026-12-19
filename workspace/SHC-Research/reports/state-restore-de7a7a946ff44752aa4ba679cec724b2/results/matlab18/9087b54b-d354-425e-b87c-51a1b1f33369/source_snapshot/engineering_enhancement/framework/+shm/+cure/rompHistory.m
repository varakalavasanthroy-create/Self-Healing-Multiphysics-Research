function out=rompHistory(p,timeEnd)
%ROMPHISTORY Candidate ROMP/catalyst/network/lumped-thermal history, SI.
% Continues beyond gel. ode15s resolves explicit activation delay in pieces.
% This computes the declared hypothesis; calibrationStatus is user provenance.
    shm.cure.validateROMP(p);
    validateattributes(timeEnd,{'double'},{'real','scalar','finite','positive'});
    y0=[p.alpha0;p.network0;p.precursor0;p.active0;p.temperature0];
    options=odeset('RelTol',1e-8,'AbsTol',1e-10,'NonNegative',1:5, ...
        'MaxStep',timeEnd/200,'Events',@gelEvent);
    breaks=unique([0,min(p.activationDelay,timeEnd),timeEnd]);
    time=[]; state=[]; gelTimes=[];
    for j=1:numel(breaks)-1
        [tt,yy,te]=ode15s(@(t,y)shm.cure.rompRates(t,y,p),breaks(j:j+1),y0,options);
        gelTimes=[gelTimes;te]; %#ok<AGROW>
        y0=yy(end,:)';
        if j>1, tt=tt(2:end); yy=yy(2:end,:); end
        time=[time;tt]; state=[state;yy]; %#ok<AGROW>
    end
    out.time=time; out.state=state;
    out.alpha=state(:,1); out.network=state(:,2);
    out.precursor=state(:,3); out.active=state(:,4); out.temperature=state(:,5);
    out.viscosity=shm.cure.viscosity(out.network,out.temperature,p);
    out.calibrationStatus=p.calibrationStatus;
    out.formulation=p.formulation;
    out.gelTime=Inf; if ~isempty(gelTimes), out.gelTime=min(gelTimes); end
    out.model='Candidate activation-propagation-network ROMP; requires formulation-specific calibration';
    out.thermalScope='Lumped heat loss, not a solved spatial thermal PDE; Biot applicability must be established';
    function [v,stop,direction]=gelEvent(~,y)
        v=y(2)-p.networkGel; stop=0; direction=1;
    end
end
