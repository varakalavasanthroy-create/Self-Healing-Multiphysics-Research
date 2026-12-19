from pathlib import Path
import json,csv,math,hashlib
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;O=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION/remaining_stages_validation/v20261116_03';D=O/'07_numerical_verification/matlab_actual';P=O/'09_figures_and_reports'
def csvread(p):
 with p.open(encoding='utf-8-sig')as f:return[{k:float(v)for k,v in r.items()}for r in csv.DictReader(f)]
shell=csvread(D/'shell_radial_FE_convergence.csv');sens=csvread(D/'shell_conditional_geometry_sensitivity.csv');profile=csvread(D/'shell_displacement_profile.csv');stress=csvread(D/'shell_stress_profile.csv');kin=csvread(D/'kinetics_RK4_convergence.csv');bar=csvread(D/'recovery_axial_bar_conditional.csv');h=csvread(D/'kinetics_equal_rate_math_history.csv');checks=[]
def record(n,ok,data):
 checks.append({'check':n,'passed':bool(ok),'actual':data});assert ok,(n,data)
ri=1-(20.14-17.76)/20.14;ab=np.linalg.solve(np.array([[1,-ri**-3],[1,-1.]]),np.array([-1.,0.]));nu=.37
expected=np.array([(1-2*nu)*ab[0]*r['radius_over_Ro']+(1+nu)*ab[1]/(2*r['radius_over_Ro']**2)for r in profile]);reported=np.array([r['exact_uE_over_pRo']for r in profile]);err=float(np.max(abs(expected-reported)));record('Independent2x2 Lamé boundary solution versus MATLAB',err<1e-11,{'max_absolute_displacement_difference':err,'AB':ab.tolist()})
maxbc=0
for r in sens:
 a=1-r['thickness_over_Ro'];A,B=np.linalg.solve([[1,-a**-3],[1,-1]],[-1,0]);c=A+B/(2*a**3);maxbc=max(maxbc,abs(c-r['inner_hoop_over_pressure']))
record('All geometry sensitivity coefficients independently checked',maxbc<1e-10,{'max_coefficient_difference':maxbc})
record('Spherical radial FE refinement in20 executed MATLAB cases',len(shell)==20 and all(np.all(np.diff([r['relative_stress_L2']for r in shell if r['thickness_over_Ro']==v])<0)for v in sorted(set(r['thickness_over_Ro']for r in shell))),{'cases':len(shell),'finest_original_ratio_stress_error':next(r['relative_stress_L2']for r in shell if abs(r['thickness_over_Ro']-(1-ri))<1e-12 and r['radial_elements']==64)})
tau=np.array([r['tau_dimensionless']for r in h]);ref=solve_ivp(lambda t,y:[1-y[0],y[0]-y[1]],(0,5),[0,0],t_eval=tau,method='DOP853',rtol=2e-12,atol=2e-14)
exact=np.array([[r['exact_alpha'],r['exact_network']]for r in h]);derr=float(np.max(abs(ref.y.T-exact)));record('Independent DOP853 versus equal-rate closed form',ref.success and derr<1e-10,{'max_error':derr,'rtol':2e-12,'atol':2e-14})
orders=[]
for b in [.5,1]:
 v=[r['maximum_absolute_error']for r in kin if r['b_over_a']==b];orders.extend((np.log(np.array(v[:-1])/v[1:])/np.log(2)).tolist())
record('Observed fourth-order RK4 in nondimensional benchmark',min(orders)>3.7 and max(orders)<4.4,{'observed_orders':orders,'no_physical_rate_assigned':True})
berr=0
for r in bar:
 f=r['weak_segment_length_fraction'];ratio=r['healed_to_matrix_E_ratio'];exact=0 if ratio==0 else 1/((1-f)+f/ratio);berr=max(berr,abs(exact-r['FE_normalized_stiffness']))
record('Independent series compliance versus18 MATLAB FE bar cases',len(bar)==18 and berr<1e-10,{'max_absolute_error':berr,'etaG_computed':False})
result={'execution_id':'remaining_stages_validation_v20261116_03','status':'PASSED_MATHEMATICAL_CROSS_CHECKS','checks':checks,'physical_validation':'NOT_ESTABLISHED','source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in D.iterdir()if p.is_file()}}
(O/'07_numerical_verification/PYTHON_INDEPENDENT_CHECKS.json').write_text(json.dumps(result,indent=2))
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def save(name):
 for ext in ['png','svg','tiff']:plt.savefig(P/(name+'.'+ext),dpi=300,bbox_inches='tight')
 plt.close()
fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
for ratio in sorted(set(r['thickness_over_Ro']for r in shell)):
 z=[r for r in shell if r['thickness_over_Ro']==ratio];ax[0].loglog([r['radial_elements']for r in z],[r['relative_stress_L2']*100 for r in z],'o-',label=f't/R={ratio:.3g}')
ax[0].set(xlabel='Radial finite elements',ylabel='Relative stress L2 error (%)',title='MATLAB radial FE versus Lamé');ax[0].legend(fontsize=8)
ax[1].plot([r['thickness_over_Ro']for r in sens],[r['inner_hoop_over_pressure']for r in sens],'o-',label='Exact thick sphere');ax[1].plot([r['thickness_over_Ro']for r in sens],[r['thin_inner_radius_hoop_over_pressure']for r in sens],'s--',label='Thin-shell approximation');ax[1].set(xlabel='t/Ro',ylabel='Inner hoop stress / applied pressure',title='Conditional geometry sensitivity');ax[1].legend(fontsize=8);fig.suptitle('MATHEMATICAL BENCHMARK — not crack-triggered rupture');save('B01_SPHERICAL_SHELL_MATH_VERIFICATION')
fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
ax[0].plot(tau,[r['RK4_alpha']for r in h],label='RK4 α');ax[0].plot(tau,[r['RK4_network']for r in h],label='RK4 network');ax[0].plot(tau,[r['exact_network']for r in h],ls='--',color='black',label='Equal-rate exact');ax[0].set(xlabel='τ (dimensionless)',ylabel='Mathematical state',title='No physical catalyst/rates assigned');ax[0].legend(fontsize=8)
for b in [.5,1]:
 z=[r for r in kin if r['b_over_a']==b];ax[1].loglog([r['dtau']for r in z],[r['maximum_absolute_error']for r in z],'o-',label=f'b/a={b}')
ax[1].set(xlabel='Δτ (dimensionless)',ylabel='Maximum absolute error');ax[1].legend();fig.suptitle('CURING-EQUATION CODE CHECK — not a DCPD cure prediction');save('B02_RESTRICTED_KINETICS_MATH_VERIFICATION')
fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
for f in sorted(set(r['weak_segment_length_fraction']for r in bar)):
 z=[r for r in bar if r['weak_segment_length_fraction']==f and r['healed_to_matrix_E_ratio']>0];ax.semilogx([r['healed_to_matrix_E_ratio']for r in z],[r['FE_normalized_stiffness']for r in z],'o-',label=f'Central length/L={f:g}')
ax.set(xlabel='Assigned dimensionless E_healed/E_matrix sensitivity coordinate',ylabel='Axial stiffness / virgin stiffness',title='Normalized 3-element bar; NOT measured recovery');ax.legend();save('B03_CONDITIONAL_AXIAL_STIFFNESS')
print(json.dumps({'checks':len(checks),'lamé_difference':err,'DOP853_reference_error':derr,'bar_compliance_error':berr,'observed_RK4_orders':orders},indent=2))
