from pathlib import Path
import csv, json, math, hashlib, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

O=Path(__file__).resolve().parent
R=O.parent
W=R/'SHC-Research'
A=W/'imports/analytical-9e20085dd0f6'
RUN=W/'results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605'
U=A/'08_uncertainty_sensitivity_reliability'
D=A/'09_optimization_engineering_design'
F=O/'figures'
F.mkdir(exist_ok=True)
manifest=[]

def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def j(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def output(fig, name, files, caption):
    for extension in ['png','svg']:
        fig.savefig(F/f'{name}.{extension}',dpi=300)
    plt.close(fig)
    manifest.append({'figure':name,'caption':caption,'sources':[{'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]})

def col(rows,key):
    return np.array([float(r[key]) for r in rows])

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#233849','axes.titlecolor':'#233849'})
blue='#23628a'; orange='#ad542d'
p=U/'p7_monteCarloConvergence.csv'; rows=read(p)
fig,ax=plt.subplots(1,2,figsize=(7.9,2.65),layout='constrained')
n=col(rows,'sampleCount'); ci=col(rows,'ci95HalfWidth')*1e6
ax[0].errorbar(n,col(rows,'meanDiameter')*1e6,yerr=ci,fmt='o-',color=blue,capsize=3)
ax[0].set(xscale='log', xlabel='Sample count',ylabel='Mean diameter (μm)',title='Estimated mean and nominal 95% half width')
ax[1].loglog(n,ci,'o-',color=blue,label='Saved half width')
ax[1].loglog(n,ci[0]*(n[0]/n)**.5,'--',color=orange,label='N⁻¹ᐟ² reference')
ax[1].set(xlabel='Sample count',ylabel='Half width (μm)',title='Precision of the simulated mean')
ax[1].legend(frameon=False)
output(fig,'population_convergence',[p],'Sample count and diameter uncertainty in the archived conditional population. The dashed line anchors an N to the minus one-half reference at the first point.')

p=U/'p10_sobol.csv'; q=U/'p10_morris.csv'; s=read(p); m=read(q)
fig,ax=plt.subplots(1,2,figsize=(8.1,3.1),layout='constrained')
names=[r['parameter'] for r in s]; v=np.arange(len(names))
ax[0].barh(v-.17,col(s,'firstOrder'),height=.32,label='First order',color=blue)
ax[0].barh(v+.17,col(s,'totalOrder'),height=.32,label='Total order',color=orange)
ax[0].set(yticks=v,yticklabels=names,xlabel='Variance index',title='Sobol indices');ax[0].invert_yaxis();ax[0].legend(frameon=False,loc='lower right')
m=m[:5]; v=np.arange(len(m))
ax[1].barh(v,col(m,'muStar'),color=blue,xerr=col(m,'sigma'),capsize=2)
ax[1].set(yticks=v,yticklabels=[r['parameter'] for r in m],xlabel='Mean absolute elementary effect',title='Morris μ* with σ bars')
ax[1].invert_yaxis()
output(fig,'rupture_sensitivity',[p,q],'Archived rupture response sensitivity. Morris bars show elementary-effect spread σ, not confidence intervals.')

p=D/'paretoObjectives.csv'; q=RUN/'phase_17/conditional_candidates.csv'
s=read(p); c=read(q)
fig,ax=plt.subplots(1,2,figsize=(8.1,2.8),layout='constrained')
x=100*col(s,'volumeFraction'); y=-100*col(s,'negativeCoverage')
ax[0].scatter(x[x<=20],y[x<=20],color=blue,label='At or below 20%')
ax[0].scatter(x[x>20],y[x>20],marker='x',color=orange,label='Above later ceiling')
ax[0].axvline(20,color=orange,linestyle=':');ax[0].set(title='Archived trade-off rows')
eligible=col(c,'geometryEligible')>0
r=RUN/'phase_17/conditional_pareto.csv'; pareto=read(r)
ax[1].scatter(100*col(c,'volumeFraction')[~eligible],100*col(c,'conditionalCoverage')[~eligible],marker='x',color=orange,label='Ineligible')
ax[1].scatter(100*col(c,'volumeFraction')[eligible],100*col(c,'conditionalCoverage')[eligible],color=blue,alpha=.65,label='Eligible')
ax[1].scatter(100*col(pareto,'volumeFraction'),100*col(pareto,'conditionalCoverage'),edgecolors='black',facecolors='none',s=54,label='Nondominated')
ax[1].axvline(20,color=orange,linestyle=':');ax[1].set(title='Saved desktop grid')
for a in ax:
    a.set(xlabel='Capsule volume fraction (%)',ylabel='Conditional coverage (%)')
    a.legend(frameon=False,fontsize=7,loc='upper left')
output(fig,'design_screen',[p,q,r],'Historical trade-off export and separate desktop 27-point design grid. Axes use percent and have panel-specific ranges. Coverage is a conditional model output.')

p=RUN/'phase_13/phase_summary.json'; q=RUN/'phase_18/synthetic_heldout.csv'; c=j(p); h=read(q)
fig,ax=plt.subplots(1,2,figsize=(8.1,2.8),layout='constrained')
t=np.arange(0,4001,100)
ax[0].plot(t,c['alpha'],color=blue,label='Conversion')
ax[0].plot(t,c['network'],color=orange,label='Network state')
ax[0].set(xlabel='Synthetic calibration time (s)',ylabel='State (dimensionless)',title='Effective-rate curve fit')
ax[0].legend(frameon=False)
t=np.arange(50,3951,100); residual=col(h,'predicted')-col(h,'observed')
ax[1].plot(t,residual*1e11,color=blue);ax[1].axhline(0,color='gray',lw=.7)
ax[1].set(xlabel='Synthetic held-out time (s)',ylabel='Prediction minus target (×10⁻¹¹)',title='Numerical self-consistency')
output(fig,'synthetic_rates',[p,q,W/'matlab/runDesktop18Phases.m'],'Saved fitted synthetic states and paired held-out differences. Times come from runDesktop18Phases.m; the held-out CSV stores the value pairs.')

p=A/'10_final_verification_validation_handover/frozen_benchmark_crosscheck.csv'; b=read(p)
fig,ax=plt.subplots(figsize=(7.9,2.3),layout='constrained')
ax.barh(range(4),col(b,'relError'),color=blue)
ax.axvline(.0005,ls='--',color=orange,label='Per-quantity code threshold')
ax.set(xscale='log',yticks=range(4),yticklabels=['Near-tip principal maximum','Remote principal maximum','Near-tip C₂','Remote C₂'],xlabel='Absolute relative difference (dimensionless)')
ax.invert_yaxis();ax.legend(frameon=False)
output(fig,'frozen_values',[p,W/'models/analytical-v1/engineering_enhancement/corrected_model/validation/regressionBenchmarks.m'],'Four analytical regression differences compared with the configured threshold. The comparison uses rounded archived values.')

p=O/'SAVED_SHELL_FIELDS.csv'
if p.exists():
    field=np.genfromtxt(p,delimiter=',',names=True)
    radius=np.unique(field['radius_m'])
    theta=np.unique(field['theta_rad'])
    ind_theta=np.searchsorted(theta,field['theta_rad'])
    ind_radius=np.searchsorted(radius,field['radius_m'])
    fig,axes=plt.subplots(1,2,figsize=(8.1,2.65),layout='constrained')
    for ax,key,title,point in zip(axes,['local_peak_principal_Pa','remote_peak_principal_Pa'],['Local near-tip loading','Uniform remote loading'],[0,90]):
        v=np.full((len(radius),len(theta)),np.nan)
        v[ind_radius,ind_theta]=field[key]*1e-6
        assert np.isfinite(v).all()
        color=ax.pcolormesh(theta*180/np.pi,radius/radius[-1],v,cmap='viridis',shading='nearest')
        ax.scatter([point],[radius[0]/radius[-1]],marker='x',c='white',s=35,linewidths=1.5)
        ax.set(xlabel='Polar angle from loading axis (°)',ylabel='Normalized radius r/b',title=title)
        fig.colorbar(color,ax=ax,label='Principal stress (MPa)')
    output(fig,'shell_loading_angles',[p,RUN/'phase_04/phase_results.mat',O/'inspect_saved_arrays.m'],'Two saved analytical principal-stress fields under distinct load fixtures. White crosses mark the reported sampled maxima; each color scale is independent.')

verification=RUN/'verification/desktop_verification.json'
report=RUN/'phase18_report.json'
receipt=j(verification)
with (O/'SAVED_MATLAB_TESTS.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['suite','test','saved_pass','saved_fail','duration_seconds','receipt'])
    root={**receipt,'orchestration':j(report)['orchestrationTests']}
    for suite,data in root.items():
        if not isinstance(data,dict):
            continue
        for test in data.get('criteria',[]):
            name=test.get('names','')
            if re.search(r'(?i)transport|fluid|capillary|washburn|filling|flow|pde|ANSYS|CFD|aperture|viscosity|conservation',name):
                continue
            writer.writerow([suite,name,test.get('passed',''),test.get('failed',''),test.get('duration',test.get('seconds','')),(report if suite=='orchestration' else verification).relative_to(R).as_posix()])

best=min(read(D/'gridSearch.csv'),key=lambda x:float(x['objective']))
ref=read(D/'refined.csv')[0]
design=j(RUN/'phase_17/phase_summary.json')
oracle=j(RUN/'phase_11/synthetic_fit_oracle.json')
d={'historical_grid_best':best,'historical_refined':ref,'historical_tradeoff_rows':len(s),'historical_rows_over_later_ceiling':int(sum(100*col(s,'volumeFraction')>20)), 'hist_max_phi':float(max(col(s,'volumeFraction'))),'desktop_grid_best':read(RUN/'phase_17/conditional_candidates.csv')[design['bestGridRow']-1],'desktop_nondominated':len(pareto),'fit':{k:v for k,v in oracle.items() if isinstance(v,(float,int,str))},'fit_rate':{k:c[k] for k in ['propagationEffective_s_inv','networkEffective_s_inv','weightedSSE','localSingularRatio']},'heldout':j(RUN/'phase_18/phase_summary.json'),'sobol_first_sum':float(sum(col(read(U/'p10_sobol.csv'),'firstOrder'))),'mc_empirical_ci_slope':float(np.polyfit(np.log(n),np.log(ci),1)[0])}
(O/'CHECKED_RESULTS.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
(O/'FIGURE_PROVENANCE.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(d,indent=2))
