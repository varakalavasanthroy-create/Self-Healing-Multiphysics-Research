function out=finiteReservoir(p,c)
%FINITERESERVOIR Causal finite-supply flow through a static piecewise-linear slit.
% SI inputs; full aperture. Uniform pre-gel chemistry uses one release-age
% clock and continues after flow stops. No mixing/FSI/spatial heat solved.
% p: x,gap,width,availableVolume,inletResistanceGeometry,supplyPressureGauge,
% gamma,thetaDeg,rho,gravity,heightSlope,timeEnd,ruptured,gasModel,
% gasInitialPressure,gasInitialVolume,gasExponent,reservoirModel,
% reservoirHeadspaceVolume,reservoirInitialPressure. All physical inputs explicit.
% gasModel: vented/trapped; reservoirModel: vented/gasExpansion.
% Positive inlet resistance regularizes viscous start; Inf means closed neck.
% Output mass checks include separate time quadrature of inlet flux.
    required={'x','gap','width','availableVolume','inletResistanceGeometry', ...
        'supplyPressureGauge','gamma','thetaDeg','rho','gravity','heightSlope', ...
        'timeEnd','ruptured','gasModel','gasInitialPressure','gasInitialVolume', ...
        'gasExponent','reservoirModel','reservoirHeadspaceVolume','reservoirInitialPressure'};
    assert(isstruct(p)&&all(isfield(p,required)),'shm:FlowInput','Explicit flow inputs required.');
    x=p.x(:); gap=p.gap(:);
    assert(numel(x)>=2&&numel(gap)==numel(x)&&isreal(x)&&isreal(gap)&& ...
        all(isfinite(x))&&all(diff(x)>0)&&all(isfinite(gap))&&all(gap>=0), ...
        'shm:FlowInput','Increasing x and nonnegative full gap required.');
    positive={'width','gamma','rho','timeEnd','gasInitialPressure','gasExponent','reservoirInitialPressure'};
    for j=1:numel(positive)
        validateattributes(p.(positive{j}),{'double'},{'real','scalar','finite','positive'});
    end
    nonnegative={'availableVolume','gravity','gasInitialVolume','reservoirHeadspaceVolume'};
    for j=1:numel(nonnegative)
        validateattributes(p.(nonnegative{j}),{'double'},{'real','scalar','finite','nonnegative'});
    end
    validateattributes(p.supplyPressureGauge,{'double'},{'real','scalar','finite'});
    validateattributes(p.heightSlope,{'double'},{'real','scalar','finite'});
    assert(isscalar(p.thetaDeg)&&isreal(p.thetaDeg)&&isfinite(p.thetaDeg)&&p.thetaDeg>=0&&p.thetaDeg<=180, ...
        'shm:FlowInput','Contact angle must be 0..180 degrees.');
    assert(isscalar(p.inletResistanceGeometry)&&isreal(p.inletResistanceGeometry)&& ...
        p.inletResistanceGeometry>0,'shm:FlowInput','Positive inlet resistance required.');
    assert(islogical(p.ruptured)&&isscalar(p.ruptured),'shm:FlowInput','ruptured must be logical.');
    assert(any(strcmp(p.gasModel,{'vented','trapped'}))&& ...
        any(strcmp(p.reservoirModel,{'vented','gasExpansion'})), 'shm:FlowInput','Unknown gas/reservoir model.');
    chemistry=shm.cure.rompHistory(c,p.timeEnd);
    domainVolume=trapz(x,p.width*gap);
    reason='';
    if ~p.ruptured, reason='INTACT_SHELL';
    elseif p.availableVolume==0, reason='NO_AVAILABLE_LIQUID';
    elseif any(gap<=0), reason='NO_CONNECTED_OPEN_PATH';
    elseif isinf(p.inletResistanceGeometry), reason='CLOSED_NECK'; end
    if ~isempty(reason)
        out=assemble(chemistry.time,zeros(size(chemistry.time)),zeros(size(chemistry.time)),reason);
        return
    end
    geometry=shm.transport.profileGeometry(x,gap,p.width,0);
    domainVolume=geometry.domainVolume; scale=p.availableVolume;
    endFraction=min(1,domainVolume/scale);
    if strcmp(p.gasModel,'trapped')
        assert(p.gasInitialVolume>min(scale,domainVolume),'shm:FlowInput', ...
            'Trapped gas requires positive residual gas throughout this benchmark domain.');
    end
    if strcmp(p.reservoirModel,'gasExpansion')
        assert(p.reservoirHeadspaceVolume>0,'shm:FlowInput','Gas-expansion supply needs positive initial headspace.');
    end
    flowEnd=min(p.timeEnd,chemistry.gelTime);
    relTol=1e-8; absTol=1e-10;
    if isfield(p,'relTol'), relTol=p.relTol; end
    if isfield(p,'absTol'), absTol=p.absTol; end
    validateattributes(relTol,{'double'},{'real','scalar','finite','positive'});
    validateattributes(absTol,{'double'},{'real','scalar','finite','positive'});
    opts=odeset('RelTol',relTol,'AbsTol',absTol,'NonNegative',1, ...
        'Events',@spent,'MaxStep',p.timeEnd/400);
    if flowEnd>0
        [time,s,te]=ode15s(@rate,[0,flowEnd],0,opts);
    else
        time=0; s=0; te=[];
    end
    s=max(min(s,endFraction),0);
    reason='TIME_END';
    if ~isempty(te)
        s(end)=endFraction;
        if domainVolume<scale, reason='DOMAIN_FILLED'; else, reason='RESERVOIR_EXHAUSTED'; end
    elseif chemistry.gelTime<=p.timeEnd
        reason='GELLED';
    end
    q=zeros(size(time));
    for j=1:numel(time), q(j)=rate(time(j),s(j))*scale; end
    % Preserve one-sided pre-stop flux for the separate quadrature check.
    % The post-stop continuation explicitly adds zero flux, avoiding a fake
    % terminal flux sample being mistaken for a measured instantaneous rate.
    if all(q==0)&&strcmp(reason,'TIME_END'), reason='PRESSURE_BLOCKED'; end
    lastTime=time(end); lastV=s(end)*scale;
    tail=chemistry.time(chemistry.time>lastTime);
    if ~isempty(tail)
        % Duplicate event time records the left/right flux jump with zero
        % time width, so trapezoidal mass quadrature adds no spurious tail.
        time=[time;lastTime;tail]; s=[s;s(end);repmat(s(end),numel(tail),1)];
        q=[q;0;zeros(size(tail))];
    end
    out=assemble(time,s*scale,q,reason);
    out.flowStopTime=lastTime;
    out.volumeAtFlowStop=lastV;

    function ds=rate(t,fraction)
        V=max(min(fraction*scale,min(scale,domainVolume)),0);
        g=shm.transport.profileGeometry(x,gap,p.width,V);
        state=interp1(chemistry.time,chemistry.state,t,'pchip');
        mu=shm.cure.viscosity(state(2),state(5),c);
        pg=p.gasInitialPressure;
        if strcmp(p.gasModel,'trapped')
            pg=pg*(p.gasInitialVolume/(p.gasInitialVolume-V))^p.gasExponent;
        end
        supply=p.supplyPressureGauge;
        if strcmp(p.reservoirModel,'gasExpansion')
            supply=p.reservoirInitialPressure*(p.reservoirHeadspaceVolume/ ...
                (p.reservoirHeadspaceVolume+V))^p.gasExponent-p.gasInitialPressure;
        end
        dp=supply-(pg-p.gasInitialPressure)+2*p.gamma*cosd(p.thetaDeg)/g.gap ...
            -p.rho*p.gravity*p.heightSlope*(g.front-x(1));
        ds=max(dp,0)/(mu*(p.inletResistanceGeometry+g.resistanceGeometry))/scale;
    end
    function [value,terminal,direction]=spent(~,s)
        value=endFraction-s; terminal=1; direction=-1;
    end
    function result=assemble(time,volume,q,stopReason)
        result.time=time; result.filledVolume=volume;
        result.flowStopTime=0; result.volumeAtFlowStop=0;
        result.remainingVolume=p.availableVolume-volume; result.flowRate=q;
        result.front=repmat(x(1),size(time));
        if all(gap>0)
            for k=1:numel(time)
                g=shm.transport.profileGeometry(x,gap,p.width,volume(k));
                result.front(k)=g.front;
            end
        end
        result.chemistry=chemistry;
        result.chemistryAtFlowTimes=interp1(chemistry.time,chemistry.state,time,'pchip');
        result.stopReason=stopReason; result.domainVolume=domainVolume;
        result.fillingFraction=0;
        if domainVolume>0, result.fillingFraction=volume(end)/domainVolume; end
        result.integratedInletVolume=trapz(time,q);
        result.fluxRelativeError=0;
        if volume(end)>0
            result.fluxRelativeError=abs(result.integratedInletVolume-volume(end))/volume(end);
        end
        result.label='Conditional reduced flow; filling is not mechanical recovery';
        result.assumptions='Static slit, homogeneous chemistry age, broad-gap approximation, no mixing or FSI';
    end
end
