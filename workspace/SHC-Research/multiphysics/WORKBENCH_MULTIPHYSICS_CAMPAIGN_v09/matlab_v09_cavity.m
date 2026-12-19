
function matlab_v09_cavity()
% Scalar hydrostatic pressure balance on archived native structural compliance.
a=jsondecode(fileread('CAVITY_INPUTS.json'));
K=a.bulk_modulus_Pa;
b=a.structure_volume_compliance_over_V0_per_Pa;
C=a.free_volume_increment_over_V0_at_ref_load/a.reference_uy_separation_m;
criticalPressure=[0,100,1000,10000];
p0values=[5e4,101325,2e5];
gasFractions=[0,1e-5,1e-4,1e-3,1e-2];
separations=[0,2.5,5,10,15,25,30,37.5,50,100,400,2800]*1e-9;
exponents=[1,1.4];
rows=[];
for p0=p0values
    for fraction=gasFractions
        for exponent=exponents
            for u=separations
                [p,r,s]=state(u,p0,fraction,exponent,K,b,C);
                rows(end+1,:)=[p0,fraction,exponent,u,p,p-p0,r,s]; %#ok<AGROW>
            end
        end
    end
end
assert(max(abs(rows(:,8)))<1e-12)
assert(all(rows(rows(:,2)>0,5)>0))
assert(max(abs(rows(rows(:,4)==0,6)))<1e-8)
p0=101325; phi=1e-4; gamma=1;
nativeU=[0,12.5,25,37.5,50]*1e-9;
nativeLine=zeros(numel(nativeU),4);
for k=1:numel(nativeU)
    [p,r,s]=state(nativeU(k),p0,phi,gamma,K,b,C);
    nativeLine(k,:)=[nativeU(k),p,p-p0,r];
end
assert(nativeLine(end,2)>3e4 && nativeLine(end,2)<p0)
% Compute signed gauge-pressure work density from the equilibrium EOS.
work=zeros(size(nativeU));
for k=2:numel(nativeU)
   pressure=nativeLine(k,2);
   integrand=@(p) (p-p0).*((1-phi).*exp(-(p-p0)./K)./K+ ...
           (phi/gamma).*(p0./p).^(1/gamma)./p);
   work(k)=a.volume_m3*integral(integrand,p0,pressure,'AbsTol',1e-15,'RelTol',1e-10);
end
assert(all(diff(work)>0));
pressureGrid=unique(sort([linspace(15000,160000,81),p0]));
volume=a.volume_m3*pv_ratio(pressureGrid,p0,phi,gamma,K);
assert(numel(pressureGrid)<=100 && all(diff(volume)<0));
assert(abs(interp1(volume,pressureGrid,a.volume_m3)-p0)<1e-4);
A_coarse_G=8.322240160655e-4;
A_coarse_u=a.reference_uy_separation_m;
Gscale=A_coarse_G*(nativeU(end)/A_coarse_u)^2;
threshold=(p0-criticalPressure).*(1/K+b)/C;
h=array2table(rows,'VariableNames',{'initial_absolute_Pa','gas_volume_fraction','polytropic_exponent', ...
    'support_separation_m','absolute_liquid_pressure_Pa','gauge_pressure_increment_Pa', ...
    'volume_ratio','pressure_balance_volume_residual'});
writetable(h,'MATLAB_CAVITY_MODEL_COMPARISON.csv');
t=array2table([pressureGrid(:),pressureGrid(:)-p0,volume(:)],'VariableNames', ...
    {'absolute_pressure_Pa','gauge_pressure_Pa','total_volume_m3'});
writetable(t,'MATLAB_PVDATA.csv');
u=struct('matlab_version',version,'reference_case',a.case, ...
    'native_reference_load_m',a.reference_uy_separation_m,'volume_m3',a.volume_m3, ...
    'native_candidate_gas_fraction',phi,'native_candidate_polytropic_exponent',gamma, ...
    'native_candidate_initial_absolute_Pa',p0,'native_candidate_temperature_C',22, ...
    'native_candidate_density_kg_m3',(1-phi)*970+phi*1.20, ...
    'native_candidate_rows_u_Pabs_dP_VoverV0',nativeLine, ...
    'native_candidate_core_potential_J',work, ...
    'maximum_comparative_volume_residual',max(abs(rows(:,8))), ...
    'linear_full_liquid_screen_Pa',criticalPressure, ...
    'linear_full_liquid_screen_crossings_m',threshold, ...
    'window_G50nm_scale_only_J_m2',Gscale, ...
    'scope','Conditional isothermal or polytropic common-pressure gas-liquid volume model, no mass transfer. Variation of absolute pressure and filling are sensitivity inputs only. For gas-free hypothetical liquid the extrapolated negative absolute pressures are arithmetic outputs outside the physical model validity.');
f=fopen('MATLAB_V09_CAVITY_RESULTS.json','w');
assert(f>=0); fprintf(f,'%s\n',jsonencode(u,'PrettyPrint',true)); fclose(f);
disp(jsonencode(u));
end

function ratio=pv_ratio(p,p0,phi,gamma,K)
ratio=(1-phi).*exp(-(p-p0)/K)+phi.*(p0./p).^(1/gamma);
end

function [p,ratio,residual]=state(u,p0,phi,gamma,K,b,C)
if phi==0
    % Analytic tangent for fully filled linear liquid case.
    p=p0-C*u/(1/K+b);
    ratio=1+C*u+b*(p-p0);
    residual=ratio-(1-(p-p0)/K);
elseif u==0
    p=p0; ratio=1; residual=0;
else
    root=@(p) (1-phi).*expm1(-(p-p0)./K)+phi.*expm1(log(p0./p)./gamma)-(C*u+b.*(p-p0));
    p=fzero(root,[p0*1e-8,p0]);
    residual=root(p);
    ratio=1+C*u+b*(p-p0);
end
end
