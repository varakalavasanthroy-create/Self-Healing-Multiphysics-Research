function runIndependentBenchmarks(out)
% MATHEMATICAL BENCHMARKS ONLY. No target rupture, cure or recovery parameters.
assert(~isfolder(out),'SHC:Immutable','New output directory required');mkdir(out);
meta=struct('execution_id','remaining_stages_validation_v20261116_03', ...
 'utc',char(datetime('now','TimeZone','UTC')),'matlab_version',version, ...
 'status','RUNNING','classification','MATHEMATICAL_BENCHMARK_NOT_MATERIAL_VALIDATION', ...
 'target_shell_failure','BLOCKED','target_cure','BLOCKED','target_recovery','BLOCKED');
try
 % Spherical symmetric3D elasticity with E and pressure normalized out.
 % r=radius/Ro, ubar=u*E/(p*Ro), sigma_bar=sigma/p. nu is legacy fixture .37.
 nu=.37;ratios=[.02,.05,.1,(20.14-17.76)/20.14,.2];counts=[8,16,32,64];shell=[];sens=[];
 for ratio=ratios
  ri=1-ratio;ro=1;A=ri^3/(1-ri^3);B=ri^3/(1-ri^3);
  hoop=A+B/(2*ri^3);sens=[sens;ratio,ri,hoop,1/hoop,ri/(2*ratio)]; %#ok<AGROW>
  for ne=counts
   [r,u,erru,errs,eq,energy,ua,sa,sf,rs]=radialFE(ri,ro,nu,ne);
   shell=[shell;ratio,ne,erru,errs,eq,energy]; %#ok<AGROW>
   if abs(ratio-ratios(4))<eps&&ne==64
    writetable(table(r,u,ua,'VariableNames',{'radius_over_Ro','FE_uE_over_pRo','exact_uE_over_pRo'}),fullfile(out,'shell_displacement_profile.csv'));
    writetable(table(rs,sa(:,1),sa(:,2),sf(:,1),sf(:,2),'VariableNames',{'radius_over_Ro','exact_radial_over_p','exact_hoop_over_p','FE_radial_over_p','FE_hoop_over_p'}),fullfile(out,'shell_stress_profile.csv'));
   end
  end
 end
 writetable(array2table(shell,'VariableNames',{'thickness_over_Ro','radial_elements','relative_displacement_L2','relative_stress_L2','relative_force_residual','relative_energy_work_error'}),fullfile(out,'shell_radial_FE_convergence.csv'));
 writetable(array2table(sens,'VariableNames',{'thickness_over_Ro','inner_radius_over_Ro','inner_hoop_over_pressure','critical_pressure_over_unknown_strength','thin_inner_radius_hoop_over_pressure'}),fullfile(out,'shell_conditional_geometry_sensitivity.csv'));
 assert(all(shell(:,5)<1e-9)&&all(shell(:,6)<1e-9),'SHC:ShellEquilibrium','Numerical equilibrium failed');
 for ratio=ratios
  v=shell(abs(shell(:,1)-ratio)<1e-12,:);assert(all(diff(v(:,3))<0)&&all(diff(v(:,4))<0),'SHC:ShellRefinement','Refinement not monotonic');
 end
 % Existing ROMP restricted subcase: alpha'=a(1-alpha), beta'=b(alpha-beta).
 % tau is NONDIMENSIONAL; a_nd=1, b_nd=.5 or1. No physical kinetic rates.
 kinetic=[];
 for b=[.5,1]
  for dt=[.2,.1,.05,.025]
   t=(0:round(5/dt))'*dt;y=zeros(numel(t),2);
   f=@(v)[1-v(1);b*(v(1)-v(2))];
   for k=2:numel(t)
    z=y(k-1,:)';k1=f(z);k2=f(z+dt*k1/2);k3=f(z+dt*k2/2);k4=f(z+dt*k3);
    y(k,:)=(z+dt*(k1+2*k2+2*k3+k4)/6)';
   end
   alpha=-expm1(-t);
   if b==1,beta=1-exp(-t).*(1+t);else,beta=1-(b*exp(-t)-exp(-b*t))/(b-1);end
   err=max(abs(y-[alpha,beta]),[],'all');kinetic=[kinetic;b,dt,err]; %#ok<AGROW>
   assert(all(y>=-1e-12,'all')&&all(y<=1+1e-12,'all')&&all(y(:,2)<=y(:,1)+1e-12),'SHC:CureBounds','Math bounds failed');
   if b==1&&dt==.025
    writetable(table(t,y(:,1),y(:,2),alpha,beta,'VariableNames',{'tau_dimensionless','RK4_alpha','RK4_network','exact_alpha','exact_network'}),fullfile(out,'kinetics_equal_rate_math_history.csv'));
   end
  end
 end
 writetable(array2table(kinetic,'VariableNames',{'b_over_a','dtau','maximum_absolute_error'}),fullfile(out,'kinetics_RK4_convergence.csv'));
 for b=[.5,1]
  v=kinetic(kinetic(:,1)==b,3);order=log(v(1:end-1)./v(2:end))/log(2);assert(all(order>3.7&order<4.4),'SHC:RKOrder','RK4 mathematical order failed');
 end
 % Three axial elements, normalized L=A=E_matrix=1. Central length fraction f.
 % r=E_healed/E_matrix is a FREE sensitivity coordinate, not measured property.
 rec=[];
 for frac=[.01,.05,.1]
  lens=[(1-frac)/2,frac,(1-frac)/2];
  for eratio=[0,.01,.1,.5,1,2]
   em=[1,eratio,1];K=zeros(4);
   for e=1:3,K(e:e+1,e:e+1)=K(e:e+1,e:e+1)+(em(e)/lens(e))*[1,-1;-1,1];end
   u=[0;0;0;1];u(2:3)=K(2:3,2:3)\(-K(2:3,[1,4])*u([1,4]));reaction=K*u;S=reaction(4);
   exact=0;if eratio>0,exact=1/(1-frac+frac/eratio);end
   err=abs(S-exact);assert(err<1e-10,'SHC:Bar','Bar compliance disagreement');
   assert(abs(reaction(1)+reaction(4))<1e-10,'SHC:BarBalance','Bar reactions not balanced');
   rec=[rec;frac,eratio,S,exact,100*S,err]; %#ok<AGROW>
  end
 end
 writetable(array2table(rec,'VariableNames',{'weak_segment_length_fraction','healed_to_matrix_E_ratio','FE_normalized_stiffness','exact_normalized_stiffness','lost_stiffness_recovery_percent_math_only','absolute_error'}),fullfile(out,'recovery_axial_bar_conditional.csv'));
 meta.status='PASSED_MATHEMATICAL_CHECKS';meta.shell_cases=size(shell,1);meta.kinetic_cases=size(kinetic,1);meta.bar_cases=size(rec,1);meta.tests=struct('shell_equilibrium',true,'shell_energy',true,'shell_refinement',true,'kinetics_bounds',true,'kinetics_RK4_order',true,'bar_exact_compliance',true,'bar_equilibrium',true);
catch e
 meta.status='FAILED_MATHEMATICAL_CHECKS';meta.error=getReport(e,'extended','hyperlinks','off');writeMeta();rethrow(e)
end
writeMeta();
function writeMeta()
 fid=fopen(fullfile(out,'execution.json'),'w');c=onCleanup(@()fclose(fid));fwrite(fid,jsonencode(meta,PrettyPrint=true));
end
end

function [r,u,erru,errs,eq,energy,ua,sa,sf,rs]=radialFE(ri,ro,nu,ne)
r=linspace(ri,ro,ne+1)';K=zeros(ne+1);F=zeros(ne+1,1);F(1)=4*pi*ri^2;
D=(1/((1+nu)*(1-2*nu)))*[1-nu,nu,nu;nu,1-nu,nu;nu,nu,1-nu];
xi=[-sqrt(3/5),0,sqrt(3/5)];wg=[5/9,8/9,5/9];
for e=1:ne
 he=r(e+1)-r(e);ke=zeros(2);
 for j=1:3
  N=[(1-xi(j))/2,(1+xi(j))/2];rr=N*r(e:e+1);B=[-1/he,1/he;N/rr;N/rr];ke=ke+(B'*D*B)*4*pi*rr^2*he/2*wg(j);
 end
 K(e:e+1,e:e+1)=K(e:e+1,e:e+1)+ke;
end
u=K\F;A=ri^3/(ro^3-ri^3);Bb=ri^3*ro^3/(ro^3-ri^3);
ua=(1-2*nu)*A*r+(1+nu)*Bb./(2*r.^2);
erru=norm(u-ua)/norm(ua);eq=norm(K*u-F)/norm(F);en=0;err=0;ref=0;sa=[];sf=[];rs=[];
for e=1:ne
 he=r(e+1)-r(e);
 for j=1:3
  N=[(1-xi(j))/2,(1+xi(j))/2];rr=N*r(e:e+1);B=[-1/he,1/he;N/rr;N/rr];strain=B*u(e:e+1);st=D*strain;
  ex=[A-Bb/rr^3;A+Bb/(2*rr^3);A+Bb/(2*rr^3)];w=4*pi*rr^2*he/2*wg(j);err=err+sum((st-ex).^2)*w;ref=ref+sum(ex.^2)*w;en=en+.5*(strain'*D*strain)*w;
  rs=[rs;rr];sa=[sa;ex'];sf=[sf;st']; %#ok<AGROW>
 end
end
errs=sqrt(err/ref);energy=abs(en-.5*(F'*u))/max(en,realmin);
end
