function out = simulateCapillaryCure(p)
%SIMULATECAPILLARYCURE Isothermal, vented-reservoir, one-front reduced model.
% No fitted material defaults. Inputs are SI; angles in degrees. The entire
% available liquid volume is initially connected to the inlet. This does NOT
% resolve concurrent shell opening, mixing, shrinkage, inertia or spatial cure.
% See ../TRANSPORT_CURE_DERIVATION.md for derivation and applicability.
    required = {'shape','x0','xEnd','width','availableVolume','mu0', ...
        'gamma','thetaDeg','inletResistanceGeometry','supplyPressureGauge', ...
        'temperatureK','timeEnd','kinetics'};
    assert(all(isfield(p,required)), 'Enhancement:Inputs', 'Missing required input.');
    positive = {'x0','xEnd','width','availableVolume','mu0','gamma', ...
        'inletResistanceGeometry','temperatureK','timeEnd'};
    for j=1:numel(positive)
        v=p.(positive{j});
        assert(isnumeric(v)&&isreal(v)&&isscalar(v)&&isfinite(v)&&v>0, ...
            'Enhancement:Inputs','Positive finite scalar required.');
    end
    assert(p.xEnd>p.x0, 'Enhancement:Inputs','xEnd must exceed x0.');
    assert(isscalar(p.thetaDeg)&&isreal(p.thetaDeg)&&isfinite(p.thetaDeg)&& ...
        p.thetaDeg>=0&&p.thetaDeg<=180, 'Enhancement:Inputs','Invalid angle.');
    assert(isscalar(p.supplyPressureGauge)&&isreal(p.supplyPressureGauge)&& ...
        isfinite(p.supplyPressureGauge),'Enhancement:Inputs','Invalid pressure.');
    if strcmp(p.shape,'constant')
        assert(isfield(p,'aperture')&&isscalar(p.aperture)&& ...
            isfinite(p.aperture)&&p.aperture>0,'Enhancement:Inputs','Invalid aperture.');
        w=@(x) p.aperture+zeros(size(x));
        volume=@(x) p.width*p.aperture*(x-p.x0);
        front=@(s) p.x0+s*p.availableVolume/(p.width*p.aperture);
        resistance=@(x) p.inletResistanceGeometry+12*(x-p.x0)/(p.width*p.aperture^3);
    elseif strcmp(p.shape,'taper')
        assert(isfield(p,'apertureScale')&&isscalar(p.apertureScale)&& ...
            isfinite(p.apertureScale)&&p.apertureScale>0,'Enhancement:Inputs','Invalid taper.');
        k=p.apertureScale;
        w=@(x) k*sqrt(x);
        volume=@(x) (2/3)*p.width*k*(x.^1.5-p.x0^1.5);
        front=@(s) (p.x0^1.5+3*s*p.availableVolume/(2*p.width*k)).^(2/3);
        resistance=@(x) p.inletResistanceGeometry+24/(p.width*k^3)*(p.x0^(-0.5)-x.^(-0.5));
    else
        error('Enhancement:Inputs','shape must be constant or taper.');
    end
    c=p.kinetics;
    fields={'A1','A2','E1','E2','m','n','alpha0','alphaGel','viscosityExponent'};
    assert(all(isfield(c,fields)),'Enhancement:Inputs','Missing kinetic fields.');
    for j=1:numel(fields)
        v=c.(fields{j});
        assert(isnumeric(v)&&isreal(v)&&isscalar(v)&&isfinite(v)&&v>=0, ...
            'Enhancement:Inputs','Invalid kinetic scalar.');
    end
    assert(c.alpha0<c.alphaGel&&c.alphaGel<1&&c.alphaGel>0&&c.n>0, ...
        'Enhancement:Inputs','Require 0 <= alpha0 < alphaGel < 1 and n>0.');
    R=8.31446261815324;
    rate1=c.A1*exp(-c.E1/(R*p.temperatureK));
    rate2=c.A2*exp(-c.E2/(R*p.temperatureK));
    sEnd=min(1,volume(p.xEnd)/p.availableVolume);
    options=odeset('RelTol',1e-8,'AbsTol',[1e-10,1e-10], ...
        'NonNegative',[1,2],'Events',@events,'MaxStep',p.timeEnd/100);
    [time,y,te,~,ie]=ode15s(@rhs,[0,p.timeEnd],[0;c.alpha0],options);
    if ~isempty(ie)
        y(end,1)=min(max(y(end,1),0),sEnd);
        if ie(end)==1
            y(end,1)=sEnd;
        else
            y(end,2)=c.alphaGel;
        end
    end
    out.time=time;
    out.front=front(max(y(:,1),0));
    out.conversion=y(:,2);
    out.filledVolume=max(y(:,1),0)*p.availableVolume;
    out.remainingVolume=p.availableVolume-out.filledVolume;
    out.flowRate=zeros(size(time));
    out.viscosity=zeros(size(time));
    for j=1:numel(time)
        [~,q,mu]=rhs(time(j),y(j,:)');
        out.flowRate(j)=q; out.viscosity(j)=mu;
    end
    if isempty(ie)
        out.stopReason='TIME_END';
        if all(out.flowRate==0), out.stopReason='PRESSURE_BLOCKED'; end
    elseif ie(end)==1
        if sEnd<1, out.stopReason='DOMAIN_FILLED'; else, out.stopReason='RESERVOIR_EXHAUSTED'; end
    else
        out.stopReason='GELLED';
    end
    out.eventTimes=te;
    out.normalizedLedgerResidual=max(abs(p.availableVolume-out.filledVolume-out.remainingVolume))/p.availableVolume;
    out.ledgerNote='Bookkeeping identity; verify dV/dt against integrated inlet flux independently.';
    out.liquidAvailable=p.availableVolume;
    out.label='REDUCED MODEL: INPUTS REQUIRE CALIBRATION; FILLED VOLUME IS NOT PROPERTY RECOVERY';

    function [dy,q,mu]=rhs(~,state)
        s=max(state(1),0); alpha=min(max(state(2),0),1);
        x=front(s);
        if alpha>=c.alphaGel
            mu=Inf; q=0;
        else
            mu=p.mu0*((c.alphaGel-c.alpha0)/(c.alphaGel-alpha))^c.viscosityExponent;
            dp=p.supplyPressureGauge+2*p.gamma*cosd(p.thetaDeg)/w(x);
            q=max(dp,0)/(mu*resistance(x));
        end
        if s>=sEnd, q=0; end
        da=(rate1+rate2*alpha^c.m)*(1-alpha)^c.n;
        dy=[q/p.availableVolume;da];
    end
    function [value,terminal,direction]=events(~,state)
        value=[sEnd-state(1);c.alphaGel-state(2)];
        terminal=[1;1]; direction=[-1;-1];
    end
end
