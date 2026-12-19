"""Prepare traceable figure assets and the optimized equation-to-slide mapping."""
from pathlib import Path
import csv
import hashlib
import json
import shutil

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1]
WORK = OUT.parent
OLD = WORK / 'MATLAB_15_STAGE_PRESENTATION'
REPORT = WORK / 'MATLAB_ONLY_REPORT'
IMPORT = WORK / 'SHC-Research/imports/analytical-9e20085dd0f6'
RUN = WORK / 'SHC-Research/results/matlab18/09745c7a-d259-4b67-aef0-2622db4f6605'
ARCHCODE = IMPORT / 'engineering_enhancement/corrected_model'
ORIGINAL = OUT / 'figures_original'
MONO = OUT / 'figures_monochrome'
ORIGINAL.mkdir(exist_ok=True)
MONO.mkdir(exist_ok=True)

TITLES = (
    'Self-Healing Microcapsule Composites',
    'MATLAB Execution Workflow',
    'Computational Methodology',
    'Microcapsule Geometry and Material Properties',
    'Mode I Crack-Tip Stress Field',
    'Core–Shell–Matrix Stress Distribution',
    'Spherical Elastic Modes and Stress Reconstruction',
    'Weibull Model for Capsule Rupture',
    'Monte Carlo Capsule Population',
    'Weibull Parameters Dominate Rupture Sensitivity',
    'Capsule Design Optimization and Pareto Trade-Off',
    'Weibull Strength Parameter Estimation',
    'ROMP Conversion and Network Growth',
    'Synthetic Prediction Error',
    'Shell Stress Results and Analytical Verification',
)

EQUATIONS = (
    ('', 'Stage rationale and run identity'),
    ('', 'Execution details and path precedence'),
    ('', 'MATLAB implementation inventory'),
    ('(1), (2) monodisperse', '(2) population mean fraction'),
    ('(6) with plane-strain closure', '(3–5, 7–8); displacement, strain, invariants and plane stress'),
    ('(9); interface continuity stated in words', '(10–13) boundary system and signed core pressure'),
    ('Legendre and displacement basis from §6; H from (14–15)', '(14–15) component kernels; (16) shell quadrature weights; elastic-core system'),
    ('(17–18) shell hazard and probability; Poisson encounter', '(18) equivalent strength; (19–21) Mori–Tanaka moduli'),
    ('Gaussian copula, lognormal transform, SE', 'Lognormal moments, sample-volume statistics and spatial diagnostics'),
    ('(22) total-order index; Morris elementary effect', '(22) first-order index and Latin hypercube construction'),
    ('(23) and volume fraction (2)', '(24) normalized constraints and exact archive/desktop incumbents'),
    ('(26–27), equivalent likelihood forms', '(25) load-scaled hazard and stable interval form of (27)'),
    ('(28), (31)', '(29–30) catalyst/thermal states and Arrhenius model'),
    ('(32) RMSE and MAE; MARE value', '(32) MARE formula and covariance propagation'),
    ('Saved sampled maxima and interface residual', 'Full limiting-case, Legendre and condition-number checks'),
)

plt.rcParams.update({
    'font.family':'Times New Roman', 'font.size':16, 'axes.labelsize':18, 'axes.titlesize':20,
    'xtick.labelsize':15, 'ytick.labelsize':15, 'legend.fontsize':15, 'axes.spines.top':False,
    'axes.spines.right':False, 'grid.color':'0.85', 'grid.linewidth':.6,
    'svg.fonttype':'path', 'mathtext.fontset':'stix', 'axes.formatter.use_mathtext':True,
    'savefig.facecolor':'white',
})


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def table(path):
    with path.open(newline='',encoding='utf-8-sig') as fd:
        return list(csv.DictReader(fd))


def col(rows,name):
    return np.array([float(x[name]) for x in rows])


def sha(path):
    with path.open('rb') as fd:
        return hashlib.file_digest(fd,'sha256').hexdigest()


def source(path):
    return {'path':path.relative_to(WORK).as_posix(),'sha256':sha(path)}


def frame(ax):
    ax.set_axisbelow(True)
    ax.grid(axis='y')


def one():
    return plt.subplots(figsize=(8.6,4.75),layout='constrained')


def pair(height=3.75):
    return plt.subplots(1,2,figsize=(12.0,height),layout='constrained')


def output(fig,name,sources,procedure,figures):
    base=MONO/name
    fig.savefig(base.with_suffix('.png'),dpi=300)
    fig.savefig(base.with_suffix('.svg'))
    plt.close(fig)
    png=base.with_suffix('.png')
    svg=base.with_suffix('.svg')
    figures[name]={
        'kind':'Monochrome reconstruction from pinned MATLAB source or data',
        'procedure':procedure,'numerical_sources':[source(p) for p in sources],
        'path':png.relative_to(OUT).as_posix(),'sha256':sha(png),'pixels':Image.open(png).size,
        'vector_source':svg.relative_to(OUT).as_posix(),'vector_sha256':sha(svg),
    }


def reproduce(figures):
    fig,ax=one()
    theta=np.linspace(-np.pi,np.pi,721)
    c=np.cos(theta/2); s=np.sin(theta/2)
    S=np.sin(3*theta/2); C=np.cos(3*theta/2)
    xx=c*(1-s*S); yy=c*(1+s*S); xy=c*s*C; zz=.35*(xx+yy)
    for values,label,style,color in zip(
        (xx,yy,xy,zz,(xx+yy+zz)/3),
        (r'$\sigma_{xx}/p$',r'$\sigma_{yy}/p$',r'$\sigma_{xy}/p$',r'$\sigma_{zz}/p$',r'$\sigma_m/p$'),
        ('-','--','-.',':',(0,(8,3,2,3,2,3))),('black','black','0.30','black','0.40'),
    ):
        ax.plot(np.degrees(theta),values,ls=style,color=color,lw=2.0,label=label)
    ax.set(xlim=(-180,180),ylim=(-.55,1.37),xlabel='Polar angle θ (degrees)',ylabel='Stress divided by p')
    ax.xaxis.set_major_locator(MultipleLocator(60))
    frame(ax)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.01),ncols=5,fontsize=15,frameon=False,
              handlelength=2.1,columnspacing=1.15)
    output(fig,'williams',[ARCHCODE/'phase9/generateAllFigures.m',ARCHCODE/'phase3/runPhase3.m',
                           ARCHCODE/'phase3/williamsCrackField.m',ARCHCODE/'config/ProjectConfig.m'],
           'Same five normalized plane-strain Williams expressions as the archived plot, sampled at 721 angles with ν = 0.35.',figures)

    fig,ax=one()
    stress=np.linspace(0,480,400)
    for m,style in zip((1.5,4.0,8.0),('-','--','-.')):
        ax.plot(stress,-np.expm1(-(stress/120)**m),color='black',linestyle=style,lw=2.25,label=f'm = {m:.1f}')
    ax.axvline(16.80,color='0.3',ls=':',lw=1.7)
    ax.annotate('Applied\n16.80 MPa',xy=(16.80,.63),xytext=(33,.81),
                arrowprops={'arrowstyle':'-','color':'0.25'},fontsize=15)
    ax.set(xlim=(0,480),ylim=(0,1.03),xlabel='Maximum principal stress (MPa)',ylabel='Point rupture probability')
    ax.yaxis.set_major_locator(MultipleLocator(.2))
    frame(ax)
    ax.legend(loc='lower right',frameon=False,title='Shape at σ₀ = 120 MPa')
    output(fig,'weibull',[ARCHCODE/'phase9/generateAllFigures.m',ARCHCODE/'phase5/weibullFailure.m',
                          ARCHCODE/'config/ProjectConfig.m',IMPORT/'10_final_verification_validation_handover/frozen_benchmark_crosscheck.csv'],
           'Exact point law at archived scale, shape and 400 stress samples. The applied marker retains the archive’s 16.80 MPa displayed precision.',figures)

    uq=IMPORT/'08_uncertainty_sensitivity_reliability'
    p=uq/'p7_monteCarloConvergence.csv'
    r=table(p)
    n=col(r,'sampleCount'); mean=col(r,'meanDiameter')*1e6; ci=col(r,'ci95HalfWidth')*1e6
    fig,ax=pair()
    ax[0].errorbar(n,mean,yerr=ci,fmt='o-',color='black',lw=1.8,capsize=4,markersize=6)
    ax[0].set(xscale='log',xlabel='Sample count',ylabel='Mean diameter (µm)',title='Mean and nominal 95% interval')
    ax[1].loglog(n,ci,'o-',lw=1.9,ms=6,color='black',label='Saved half-width')
    ax[1].loglog(n,ci[0]*np.sqrt(n[0]/n),'--',lw=1.6,color='0.33',label=r'$N^{-1/2}$ reference')
    ax[1].set(xlabel='Sample count',ylabel='Half-width (µm)',title='Precision of the mean')
    ax[1].legend(frameon=False)
    for a in ax: frame(a)
    output(fig,'monte_carlo',[p],'All four archived sample counts, means and half-widths. Dashed reference anchored to the first interval.',figures)

    p=uq/'p10_sobol.csv'; q=uq/'p10_morris.csv'
    s=table(p); m=table(q)[:5]
    short={'shellSigma0':'Strength scale','shellWeibullM':'Weibull shape','capsuleDiameter':'Diameter',
           'shellThickness':'Shell thickness','shellE':'Shell modulus'}
    fig,ax=pair()
    pos=np.arange(len(s))
    ax[0].barh(pos-.18,col(s,'firstOrder'),.31,facecolor='white',edgecolor='black',hatch='///',label='First order')
    ax[0].barh(pos+.18,col(s,'totalOrder'),.31,facecolor='0.20',edgecolor='black',label='Total order')
    ax[0].set(xlabel='Variance index',yticks=pos,yticklabels=[short[x['parameter']] for x in s],title='Sobol variance contributions')
    ax[0].legend(frameon=False,loc='lower right')
    pos=np.arange(len(m))
    ax[1].barh(pos,col(m,'muStar'),.44,xerr=col(m,'sigma'),capsize=4,facecolor='0.72',edgecolor='black')
    ax[1].set(xlabel='Mean absolute elementary effect',yticks=pos,yticklabels=[short[x['parameter']] for x in m],title='Morris effects (whiskers show σ)')
    for a in ax: a.invert_yaxis()
    output(fig,'sensitivity',[p,q],'All five original Sobol first/total values and five Morris μ* and σ pairs for the archived rupture response.',figures)

    p=IMPORT/'09_optimization_engineering_design/paretoObjectives.csv'
    q=RUN/'phase_17/conditional_candidates.csv'; r=RUN/'phase_17/conditional_pareto.csv'
    old=table(p); grid=table(q); pareto=table(r)
    v=100*col(old,'volumeFraction'); y=-100*col(old,'negativeCoverage')
    fig,ax=pair(3.65)
    ax[0].scatter(v[v<=20],y[v<=20],s=32,color='black',label='At or below 20%')
    ax[0].scatter(v[v>20],y[v>20],s=44,marker='x',color='0.30',label='Above later ceiling')
    ok=col(grid,'geometryEligible')>0
    gv=100*col(grid,'volumeFraction'); gy=100*col(grid,'conditionalCoverage')
    ax[1].scatter(gv[ok],gy[ok],s=23,color='black',label='Eligible')
    ax[1].scatter(gv[~ok],gy[~ok],s=44,marker='x',color='0.30',label='Ineligible')
    ax[1].scatter(100*col(pareto,'volumeFraction'),100*col(pareto,'conditionalCoverage'),s=87,
                  facecolor='none',edgecolor='black',marker='o',label='Nondominated')
    ax[0].set_title('Archived trade-off'); ax[1].set_title('Desktop candidate grid')
    for a in ax:
        a.axvline(20,color='0.37',ls=':',lw=1.4)
        a.set(xlabel='Capsule volume fraction (%)',ylabel='Conditional coverage (%)')
        a.legend(frameon=True,facecolor='white',edgecolor='white',framealpha=1,fontsize=13,loc='upper left')
    output(fig,'design',[p,q,r],'All archived trade-off points and all 27 desktop candidate rows, with the saved six-row nondominated subset and separate axis scales.',figures)

    driver=WORK/'SHC-Research/matlab/runDesktop18Phases.m'
    p=RUN/'phase_13/phase_summary.json'; q=RUN/'phase_18/synthetic_heldout.csv'
    c=load_json(p)
    fig,ax=one()
    t=np.arange(0,4001,100)
    assert len(t)==len(c['alpha'])==len(c['network'])
    ax.plot(t,c['alpha'],color='black',lw=2.4,label='Conversion α')
    ax.plot(t,c['network'],color='black',lw=2.1,ls='--',label='Network progress β')
    ax.set(xlabel='Synthetic calibration time (s)',ylabel='State (dimensionless)',ylim=(0,1.04))
    frame(ax); ax.legend(frameon=False,loc='lower right')
    output(fig,'cure',[p,driver],'Plots the 41 stored synthetic Phase 13 conversion and network states against the driver time grid.',figures)

    fig,ax=one()
    r=table(q); times=np.arange(50,3951,100)
    assert len(times)==len(r)==40
    err=col(r,'predicted')-col(r,'observed')
    ax.axhline(0,color='0.4',lw=1.1,ls='--')
    ax.plot(times,err*1e11,color='black',lw=2.0)
    ax.set(xlabel='Synthetic held-out time (s)',ylabel='Prediction minus target (×10⁻¹¹)')
    ax.yaxis.set_major_locator(MultipleLocator(.5))
    frame(ax)
    output(fig,'residual',[q,driver,RUN/'phase_18/phase_summary.json'],
           'Uses all 40 paired predictions minus targets, scaled by 10¹¹ for the axis label, with the saved driver times.',figures)

    p=REPORT/'SAVED_SHELL_FIELDS.csv'
    field=np.genfromtxt(p,delimiter=',',names=True)
    radius=np.unique(field['radius_m']); theta=np.unique(field['theta_rad'])
    i=np.searchsorted(radius,field['radius_m']); j=np.searchsorted(theta,field['theta_rad'])
    fig,axes=pair(3.72)
    for ax,key,title,levels in zip(
        axes,('local_peak_principal_Pa','remote_peak_principal_Pa'),
        ('Local near-tip loading','Uniform remote loading'),
        ([13,14,15,16],[1,2,3,4,5]),
    ):
        v=np.full((len(radius),len(theta)),np.nan)
        v[i,j]=field[key]*1e-6
        assert np.isfinite(v).all()
        r=radius/radius[-1]; deg=np.degrees(theta)
        cs=ax.contour(deg,r,v,levels=levels,colors='black',linewidths=1.28)
        ax.clabel(cs,fmt='%g',inline=True,fontsize=15)
        m,n=np.unravel_index(v.argmax(),v.shape)
        ax.plot(deg[n],r[m],marker='x',ms=10,mew=2.1,color='black',clip_on=False)
        ax.set(xlim=(deg[0],deg[-1]),ylim=(r[0],r[-1]),xticks=[0,45,90,135,180],
               xlabel='Polar angle from loading axis (degrees)',ylabel='Normalized radius r/b',title=title)
        ax.spines[['top','right']].set_visible(True)
    output(fig,'principal_stress',[p,RUN/'phase_04/phase_results.mat',REPORT/'inspect_saved_arrays.m'],
           'Contours of both unmodified saved principal-stress fields in MPa, independent contour levels, with crosses at the two sampled maxima.',figures)


def review_equation_objects():
    original=load_json(OLD/'quality_checks/native_equations.json')
    categories={
        'Essential governing equation':{1,2,7,11,12,17,18,19,25,30,34,37,38,39,42,43,44,50,53},
        'Necessary supporting equation':{3,5,8,10,24,26,32,35,46,47,48},
        'Intermediate derivation':{4,6,9,20,21,22,27,28,29,31,41,49,51,52},
        'Repeated expression':{45},
        'Implementation-specific equation':{13,14,15,16,23,33,36,40,54},
        'Verification equation':{55,56},
    }
    assert set().union(*categories.values())==set(range(1,57))
    mixed={3:'Monodisperse expression retained. Population fraction stays in the report.',
           8:'Shear stress retained. Displacements stay in the report.',
           24:'Poisson result retained in combined exponent form.',
           26:'Positive stress definition retained. Equivalent strength stays in the report.',
           32:'Standard error retained. Number density and half-width formulas stay in the report.',
           35:'The graph and reported values retain μ*. Definition stays in the report.',
           42:'Retained in equivalent H-prime form.',
           56:'Point residual and MARE value retained. MARE definition stays in the report.'}
    return [{ 'object':ident,'stage':entry['slide'],'original_latex':entry['tex'],
              'classification':next(name for name,numbers in categories.items() if int(ident.rsplit('_',1)[1]) in numbers),
              'split_or_reformatted_expression':mixed.get(int(ident.rsplit('_',1)[1]),'')}
            for ident,entry in original.items()]


def main():
    previous=load_json(OLD/'source_mapping/Equation_Figure_Mapping.json')
    prior_manifest=load_json(OLD/'source_mapping/Presentation_Source_Manifest.json')
    key_by_stage={1:'cutaway',3:'population3d',5:'williams',6:'radial',7:'angular',8:'weibull',9:'monte_carlo',
                  10:'sensitivity',11:'design',13:'cure',14:'residual',15:'principal_stress'}
    figures={}
    reproduce(figures)
    mapping=[]
    manifest_stages=[]
    for stage, record in enumerate(previous,1):
        assets=[]
        for f in record['figures']:
            if not f.get('prepared_image'): continue
            original=WORK/f['local_source_path']
            assert sha(original)==f['original_source_sha256'], original
            prepared=OLD/f['prepared_image']
            assert sha(prepared)==f['image_sha256'], prepared
            archived=ORIGINAL/f"{stage:02d}_{original.name}"
            shutil.copyfile(original,archived)
            assets.append({'atlas_page':f['atlas_page_number'],'filename':original.name,
                           'workspace_original':source(original),'preserved_original':archived.relative_to(OUT).as_posix()})
            if stage in (1,3,6,7):
                shown=ORIGINAL/f'{stage:02d}_display_{original.name}'
                crop=f.get('normalized_crop')
                if stage==1:
                    crop=(0,.105,.485,.845)
                    with Image.open(original) as img:
                        img.crop(tuple(round(b*a) for a,b in zip(img.size*2,crop))).save(shown)
                else:
                    shutil.copyfile(prepared,shown)
                figures[key_by_stage[stage]]={'kind':'Original source figure or documented original crop',
                    'path':shown.relative_to(OUT).as_posix(),'sha256':sha(shown),'pixels':Image.open(shown).size,
                    'numerical_sources':f.get('underlying_data',[]),'crop':crop}
        display=figures.get(key_by_stage.get(stage),{'kind':'Editable explanatory drawing based on prior source mapping'})
        mapping.append({
            'slide':stage,'title':TITLES[stage-1],'report_section':record['engineering_report_section'],
            'report_pages':record['engineering_report_pdf_pages'],
            'equations_displayed':EQUATIONS[stage-1][0],'derivations_preserved_externally':EQUATIONS[stage-1][1],
            'all_original_equation_numbers':','.join(map(str,record['equation_numbers'])),
            'matlab_functions':' / '.join(record['matlab_functions']),
            'atlas_page':', '.join(str(a['atlas_page']) for a in assets),
            'original_figure':', '.join(a['filename'] for a in assets),
            'display_figure':display.get('path','Native PowerPoint shapes'),
            'display_figure_sha256':display.get('sha256',''),
            'preserved_exact_result':record['primary_result_value'],
            'evidence':record['evidence_classification'],
        })
        manifest_stages.append({'slide':stage,'display':display,'originals':assets,
            'prior_numerical_sources':record['numerical_source_files']})
    with (OUT/'Equation_Figure_Mapping_Optimized.csv').open('w',encoding='utf-8-sig',newline='') as fd:
        w=csv.DictWriter(fd,fieldnames=list(mapping[0]))
        w.writeheader(); w.writerows(mapping)
    manifest={'original_deck':source(next((OLD/'presentation').glob('*.pptx'))),
              'original_pdf':source(next((OLD/'presentation').glob('*.pdf'))),
              'source_report':prior_manifest['report'],'atlas':prior_manifest['atlas'],
              'accepted_run':prior_manifest['accepted_desktop'],
              'previous_mapping':source(OLD/'source_mapping/Equation_Figure_Mapping.json'),
              'previous_manifest':source(OLD/'source_mapping/Presentation_Source_Manifest.json'),
              'crosswalk':prior_manifest['existing_crosswalk'],
              'external_solver_note':'Simulink comparison not executed. No ANSYS or Fluent validation claim.',
              'figure_notes':'Slides use 300-dpi PNG exports of regenerated plots. SVG source versions are kept beside them. The cutaway, archived placement and the two elasticity plots preserve their original colours, labels and data.',
              'original_equation_object_review':review_equation_objects(),
              'stages':manifest_stages,'figures':figures,'mapping':mapping}
    (OUT/'Figure_Source_Manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Prepared {len(figures)} figure placements and {len(mapping)} mapped stages.')


if __name__=='__main__':
    main()
