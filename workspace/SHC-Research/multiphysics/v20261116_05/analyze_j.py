import csv,json,re
from pathlib import Path
import numpy as np
from common import HERE,PRIOR,save
def readrows(p):return list(csv.DictReader(p.open()))
def main():
    rows=readrows(HERE/'INDEPENDENT_DOMAIN_J_RESULTS.csv');comparisons=[];summary=[]
    for family in ['I','II','III','I_II_III']:
        levels=[]
        for level in range(3):
            case=f'{family}_L{level}_A02';src=PRIOR/'HOMOGENEOUS_BENCHMARK'/case
            m=json.loads((src/'manifest.json').read_text());K=np.array(m['K_Pa_sqrt_m']);nu=m['nu'];E=m['E_Pa']
            G=((1-nu*nu)*sum(K[:2]**2)+(1+nu)*K[2]**2)/E
            a=[r for r in rows if r['case']==case];fine=[r for r in a if r['order']=='4'];native=np.loadtxt(src/'fracture.csv',delimiter=',',skiprows=1)
            for r in fine:
                node=int(r['tip_node']);n=native[(native[:,0]==node)&np.isin(native[:,1],[3,4,5])];J=float(r['J_N_m']);Jnative=float(np.mean(n[:,5]))
                kg=((1-nu*nu)*np.sum(n[:,2:4]**2,axis=1)+(1+nu)*n[:,4]**2)/E
                comparisons.append({**r,'analytical_G_N_m':G,'reference_error':abs(J/G-1),'native_CINT_J_mean_N_m':Jnative,'native_J_difference':abs(J/Jnative-1),'native_K_based_G_N_m':float(kg.mean()),'K_based_difference':abs(J/kg.mean()-1)})
            spreads=[];quad=[]
            for tip in sorted({r['tip_node'] for r in fine}):
                v=np.array([float(r['J_N_m']) for r in fine if r['tip_node']==tip]);spreads.append(float(np.ptp(v)/G))
            for r in fine:
                other=next(s for s in a if s['order']=='3' and s['tip_node']==r['tip_node'] and s['domain']==r['domain']);quad.append(abs(float(r['J_N_m'])/float(other['J_N_m'])-1))
            cons=json.loads((HERE/'independent_runs'/case/'order4/field_consistency.json').read_text())
            result=dict(family=family,level=level,G_reference_N_m=G,J_mean_N_m=float(np.mean([float(r['J_N_m']) for r in fine])),max_reference_error=max(abs(float(r['J_N_m'])/G-1) for r in fine),domain_spread_max=max(spreads),quadrature_4_vs_3_max=max(quad),field_consistency=cons)
            summary.append(result);levels.append(result)
        levels[-1]['fine_middle_change']=abs(levels[-1]['J_mean_N_m']/levels[-2]['J_mean_N_m']-1)
        levels[-1]['fine_error_less_than_coarse']=levels[-1]['max_reference_error']<levels[0]['max_reference_error']
    with (HERE/'J_CONTOUR_AND_FRONT_DISTRIBUTIONS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(comparisons[0]));w.writeheader();w.writerows(comparisons)
    save(HERE/'J_SUMMARY.json',summary)
    quality=[]
    for case in sorted({r['case'] for r in rows}):
        src=PRIOR/'HOMOGENEOUS_BENCHMARK'/case;err=(src/'crack.err').read_text(errors='replace')
        pairs=re.findall(r'(?:Wedge|Brick)\s+element\s+(\d+)\s+has an aspect ratio of\s+([\d.E+-]+)',err,re.I)
        warnings={int(n):float(v) for n,v in pairs}
        elements=readrows(HERE/'independent_runs'/case/'order4/element_quality.csv')
        out=HERE/'mesh_quality';out.mkdir(exist_ok=True)
        with (out/(case+'.csv')).open('w',newline='') as f:
            w=csv.writer(f);w.writerow(list(elements[0])+['native_aspect_ratio_warning'])
            for r in elements:w.writerow(list(r.values())+[warnings.get(int(r['element_id']),'')])
        q=dict(case=case,native_aspect_warning_elements=len(warnings),max_reported_aspect_ratio=max(warnings.values(),default=None),min_scaled_jacobian=min(float(r['scaled_jacobian_min']) for r in elements),max_jac_condition=max(float(r['jacobian_condition_max']) for r in elements),max_warned_centroid_radius_m=max((float(r['centroid_radius_m']) for r in elements if int(r['element_id']) in warnings),default=None))
        contributions=[]
        for p in (HERE/'independent_runs'/case/'order4').glob('front*_domain*.npz'):
            a=np.load(p);mask=np.isin(a['element_ids'],list(warnings));c=a['contribution_N_per_m']
            contributions.append(dict(domain_file=str(p.relative_to(HERE)),warned_signed_contribution_N_m=float(c[mask].sum()),warned_abs_contribution_N_m=float(abs(c[mask]).sum()),total_J_N_m=float(c.sum())))
        q['contributions']=contributions;quality.append(q)
    save(HERE/'MESH_QUALITY_SUMMARY.json',quality)
    print('Independent fine-mesh results',[(r['family'],r['J_mean_N_m'],r['max_reference_error'],r['domain_spread_max']) for r in summary if r['level']==2])
if __name__=='__main__':main()
