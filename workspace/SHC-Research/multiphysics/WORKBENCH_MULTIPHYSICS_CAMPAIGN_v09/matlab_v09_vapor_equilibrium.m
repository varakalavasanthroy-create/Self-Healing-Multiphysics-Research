
function matlab_v09_vapor_equilibrium()
% Conditional pure-liquid isothermal phase equilibrium. No kinetics or gas nuclei.
ref=jsondecode(fileread('CAVITY_INPUTS.json'));
K=ref.bulk_modulus_Pa;
V0=ref.volume_m3;
C=ref.free_volume_increment_over_V0_at_ref_load/ref.reference_uy_separation_m;
B=ref.structure_volume_compliance_over_V0_per_Pa;
p0=101325;
pSat=186; % Shell DCPD 94% technical data, at 20 degC. Comparator only.
rho0=970; % Fixture value. The supplier's density statement is at 30 degC.
temperature=293.15;
molarMass=0.132202;
gasConstant=8.31446261815324;
mass=rho0*V0;
vL=exp(-(pSat-p0)/K)/rho0;
vG=gasConstant*temperature/(pSat*molarMass);
uBoundary=(rho0*vL-1-B*(pSat-p0))/C;
u=unique(sort([0:2.5:50,75,100]*1e-9));
u=sort([u,uBoundary]);
results=zeros(numel(u),7);
for i=1:numel(u)
    sep=u(i);
    if sep<uBoundary
        if sep==0
            p=p0;
        else
            p=fzero(@(x) expm1(-(x-p0)/K)-C*sep-B*(x-p0),[pSat,p0]);
        end
        fractionMass=0;
        actualFluidV=V0*exp(-(p-p0)/K);
    else
        p=pSat;
        actualGeomSpecificVolume=(1+C*sep+B*(p-p0))/rho0;
        fractionMass=(actualGeomSpecificVolume-vL)/(vG-vL);
        actualFluidV=mass*(vL+fractionMass*(vG-vL));
    end
    actualGeomV=V0*(1+C*sep+B*(p-p0));
    fractionVolume=mass*fractionMass*vG/actualGeomV;
    results(i,:)=[sep,p,actualGeomV,fractionMass,fractionVolume,actualFluidV, ...
                  (actualFluidV-actualGeomV)/V0];
end
assert(all(results(:,4)>=-2e-16) && all(results(:,4)<1e-6));
assert(all(results(:,5)>=-2e-16) && all(results(:,5)<1e-3));
assert(max(abs(results(:,7)))<5e-13);
writetable(array2table(results,'VariableNames',{'support_separation_m','equilibrium_absolute_pressure_Pa', ...
  'geometry_volume_m3','vapor_mass_fraction','vapor_volume_fraction','phase_volume_m3','relative_volume_residual'}), ...
  'MATLAB_VAPOR_EQUILIBRIUM.csv');
ix=find(abs(u-50e-9)<1e-16,1);
r=struct('model','MODEL_C_CONDITIONAL_ISOTHERMAL_FIXED_MASS_EQUILIBRIUM', ...
  'matlab_version',version,'initial_absolute_Pa',p0,'temperature_K',temperature, ...
  'comparator_vapor_pressure_Pa',pSat,'equilibrium_saturation_pressure_screen_displacement_m',uBoundary, ...
  'saturated_vapor_density_kg_m3',1/vG,'saturated_liquid_density_kg_m3',1/vL, ...
  'terminal_50nm_vapor_mass_fraction',results(ix,4),'terminal_50nm_vapor_volume_fraction',results(ix,5), ...
  'max_relative_volume_residual',max(abs(results(:,7))), ...
  'scope','Material-vapor-pressure comparator only. The latent heat sink, amount of nuclei and the kinetics of appearance are unresolved. This lever rule is a phase-equilibrium illustration, not specimen cavitation prediction.');
fid=fopen('MATLAB_VAPOR_EQUILIBRIUM.json','w');
assert(fid>=0); fprintf(fid,'%s\n',jsonencode(r,'PrettyPrint',true)); fclose(fid);
disp(jsonencode(r))
end
