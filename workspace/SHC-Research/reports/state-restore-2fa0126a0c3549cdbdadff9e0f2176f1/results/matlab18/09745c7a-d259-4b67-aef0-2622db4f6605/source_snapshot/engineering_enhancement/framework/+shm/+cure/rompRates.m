function dy=rompRates(t,y,p)
%ROMPRATES Candidate activation/ROMP/network ODE, NOT an established fit.
% y=[alpha; beta; precursor_mol_m3; active_mol_m3; temperature_K].
% beta is an independent network index, not assumed equal to heat conversion.
% Caller validates p once with validateROMP. Spatial catalyst transport,
% vitrification, inhibitors, and multistep chemistry need measured extensions.
    R=8.31446261815324;
    alpha=min(max(y(1),0),1); beta=min(max(y(2),0),alpha);
    precursor=max(y(3),0); active=max(y(4),0); T=max(y(5),realmin);
    ka=p.Aactivation*exp(-p.Eactivation/(R*T))*(t>=p.activationDelay);
    kd=p.Adeactivation*exp(-p.Edeactivation/(R*T));
    kp=p.Apropagation*exp(-p.Epropagation/(R*T));
    kx=p.Anetwork*exp(-p.Enetwork/(R*T));
    da=kp*active*(1-alpha)^p.reactionOrder;
    db=kx*active*max(alpha-beta,0);
    dT=0;
    if p.thermal
        dT=(p.heatROMP*da+p.heatNetwork*db)/p.heatCapacity ...
            -(T-p.ambientTemperature)/p.thermalTime;
    end
    dy=[da;db;-ka*precursor;ka*precursor-kd*active;dT];
end
