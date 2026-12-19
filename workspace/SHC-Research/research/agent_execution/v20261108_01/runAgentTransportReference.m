function report=runAgentTransportReference(outputFolder)
arguments
    outputFolder (1,:) char
end
assert(~isfolder(outputFolder),'agents:Preserve','Fresh output required');
h=10e-6;L=1e-3;mu=.004;rho=970;dp=1;
u=@(y)dp*y.*(h-y)/(2*mu*L);
q=integral(u,0,h,'AbsTol',1e-25,'RelTol',1e-12);
closed=h^3*dp/(12*mu*L);tau=dp*h/(2*L);
assert(abs(q/closed-1)<1e-12,'agents:Quadrature','Independent quadrature failed');
assert(abs(2*tau*L-dp*h)<1e-18,'agents:Balance','Wall-force balance failed');
assert(u(0)==0 && u(h)==0 && abs(u(h/2)/(q/h)-1.5)<1e-12,'agents:Profile','Profile checks failed');
report=struct('execution_id','agent_execution_20261108_01','observed_at_utc',char(datetime('now',TimeZone='UTC')),...
 'matlab_version',version,'h_m',h,'L_m',L,'mu_Pa_s',mu,'rho_kg_m3',rho,'delta_p_Pa',dp,...
 'flow_per_depth_m2_s',q,'mass_flow_kg_s_per_m_depth',rho*q,'mean_velocity_m_s',q/h,...
 'wall_shear_Pa',tau,'Re_aperture',rho*(q/h)*h/mu,'checks_passed',true,...
 'scope','Synthetic steady planar-slit verification, not target DCPD delivery or coupled capsule release');
mkdir(outputFolder);fid=fopen(fullfile(outputFolder,'reference.json'),'w');assert(fid>0);cleanup=onCleanup(@()fclose(fid));
fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));
end
