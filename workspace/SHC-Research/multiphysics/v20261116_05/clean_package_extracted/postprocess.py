"""Execute domain J using real RST fields. No MAPDL launch, no reference substitution."""
from pathlib import Path
import json,csv,sys,re
import numpy as np
from ansys.mapdl import reader
from common import HERE,ROOT,PRIOR,sha,save,utc
from domain_j import evaluate,domain,integrate,face_graph

def export_native(folder,out):
    out.mkdir(parents=True,exist_ok=False)
    inp=folder/'crack.inp';rst=folder/'crack.rst'
    r=reader.read_binary(rst)
    nodes=np.array(r.mesh.nnum,int);x=np.array(r.mesh.nodes);lookup={int(n):i for i,n in enumerate(nodes)}
    un,uv=r.nodal_solution(0);umap={int(n):a for n,a in zip(un,uv)};u=np.array([umap[int(n)][:3] for n in nodes])
    elems=sorted(r.mesh.elem,key=lambda e:e[8]);enums=np.array([e[8] for e in elems],int)
    conn=np.array([[lookup[int(n)] for n in e[10:18]] for e in elems],int)
    ekey={int(a):int(b) for a,b in r.mesh.ekey};etype=np.array([ekey[int(e[1])] for e in elems]);mat=np.array([int(e[0]) for e in elems]);sections=np.array([int(e[3]) for e in elems])
    front=np.array([lookup[int(n)] for n in r.mesh.node_components['CRACK_FRONT']]);front=front[np.argsort(x[front,2])]
    E=float(re.search(r'MP,EX,1,([^\s]+)',inp.read_text()).group(1));nu=float(re.search(r'MP,PRXY,1,([^\s]+)',inp.read_text()).group(1))
    natives={}
    for kind in ['ENG','ENS','EEL']:
        ids,data,_=r.element_solution_data(0,kind);mapping={int(n):np.array(v) for n,v in zip(ids,data)}
        offsets=np.cumsum([0]+[len(mapping[int(e)]) for e in enums]);natives[kind+'_offsets']=offsets;natives[kind]=np.concatenate([mapping[int(e)] for e in enums])
    ids,data,_=r.element_solution_data(0,'ENG');energy={int(n):v for n,v in zip(ids,data)}
    vol=np.array([energy[int(n)][0] for n in enums]);sene=np.array([energy[int(n)][1] for n in enums])
    # Existing direct ETABLE mean stresses; never use them as analytical fields.
    raw=np.loadtxt(folder/'stress.csv',delimiter=',',skiprows=1);smap={int(a[0]):a[2:8] for a in raw};native_mean=np.array([smap[int(n)] for n in enums])
    rf,rfn,rfdof=r.nodal_reaction_forces(0);halfwork=.5*sum(float(f)*umap[int(n)][int(d)-1] for f,n,d in zip(rf,rfn,rfdof))
    target=out/'fields.npz'
    np.savez_compressed(target,node_ids=nodes,x=x,u=u,element_ids=enums,conn=conn,material=mat,sections=sections,etype=etype,front=front,E=E,nu=nu,native_volume=vol,native_energy=sene,native_mean_stress=native_mean,**natives)
    source=[dict(path=str(p.resolve()),relative_to_workspace=str(p.relative_to(ROOT)).replace('\\','/'),sha256=sha(p),bytes=p.stat().st_size) for p in [inp,rst,folder/'solver.out',folder/'crack.err',folder/'stress.csv',folder/'fracture.csv']]
    save(out/'manifest.json',dict(source=source,export_sha256=sha(target),provenance='DIRECT_NATIVE_RST_GEOMETRY_DISPLACEMENTS_AND_STORED_ELEMENT_RECORDS',
        reconstructed_fields='Ordinary isoparametric nodal gradient; not inaccessible enhanced strain',E_Pa=E,nu=nu,
        stress_order='xx,yy,zz,xy,yz,xz; tensors use physical shear; EEL raw stored engineering shear not silently reinterpreted',
        ENG_schema='0=volume_m3,1=SENE_J; independently checked against native postprocessing and half reaction work in this stage',
        gauss_point_status='No raw native Gauss-point stress coordinates retrieved: ENS/EEL are stored element-node outputs, not claimed Gauss data',
        native_energy_J=float(sum(sene)),half_reaction_work_J=halfwork,half_work_error=abs(halfwork/sum(sene)-1),
        keyopt_2=2,element_family='SOLID185',native_field_unit_flag='User Defined; deck SI',
        warnings=(folder/'solver.out').read_text(errors='replace').count('*** WARNING ***')))
    return np.load(target),json.loads((out/'manifest.json').read_text())
def run_case(folder,out,label):
    data,manifest=export_native(folder,out)
    args=[data[k] for k in ['x','u','conn','material','etype','E','nu']]
    x=data['x'];conn=data['conn'];front=data['front'];graph=face_graph(conn)
    indices=[i for i in range(1,len(front)-1) if .25-1e-12<=(x[front[i],2]-x[front[0],2])/(x[front[-1],2]-x[front[0],2])<=.75+1e-12]
    criteria=json.loads((HERE/'criteria.json').read_text());rows=[]
    for order in criteria['gauss_orders']:
        fields=evaluate(*args,order=order)
        diag=out/f'order{order}';diag.mkdir()
        native_s=data['native_mean_stress'];ii=[0,1,2,0,1,0];jj=[0,1,2,1,2,2]
        rec=fields['stress_mean'][:,ii,jj];vol=fields['volume']
        rho=np.linalg.norm(x[conn].mean(axis=1)[:,:2]-x[front[len(front)//2],:2],axis=1)
        mask=(rho>=.000125)&(rho<=.00075)
        stress_error=np.sqrt(np.sum((rec[mask]-native_s[mask])**2*vol[mask,None])/np.sum(native_s[mask]**2*vol[mask,None]))
        save(diag/'field_consistency.json',dict(reconstructed_energy_J=float(fields['energy'].sum()),native_energy_J=float(data['native_energy'].sum()),
            relative_energy_error=float(abs(fields['energy'].sum()/data['native_energy'].sum()-1)),annular_mean_stress_error=float(stress_error),
            volume_error=float(abs(vol.sum()/data['native_volume'].sum()-1)),max_jacobian_condition=float(fields['jac_condition'].max()),
            minimum_scaled_jacobian=float(fields['scaled_jac_min'].min())))
        if order==4:
            # Persist derived quadrature fields; clearly distinguished from raw native records.
            np.savez_compressed(diag/'reconstructed_quadrature_fields.npz',G=fields['G'],stress=fields['stress'],eps=fields['eps'],W=fields['W'],dv=fields['dv'],N=fields['N'],energy=fields['energy'])
        with (diag/'element_quality.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['element_id','centroid_radius_m','jacobian_det_min_m3','jacobian_condition_max','scaled_jacobian_min','volume_m3','reconstructed_energy_J','native_energy_J'])
            w.writerows(zip(data['element_ids'],rho,fields['det_min'],fields['jac_condition'],fields['scaled_jac_min'],vol,fields['energy'],data['native_energy']))
        for i in indices:
            for domain_id,(inner,outer) in enumerate(criteria['domains_m'],1):
                d=domain(x,conn,front,i,inner,outer,graph=graph)
                J,contributions,qn,qg=integrate(fields,conn,d)
                ids=d['active'];prefix=f'front{int(data["node_ids"][d["tip"]])}_domain{domain_id}'
                np.savez_compressed(diag/(prefix+'.npz'),element_ids=data['element_ids'][ids],q_node_values=qn,contribution_N_per_m=contributions,normalization_m=d['normalization_m'],inner_m=inner,outer_m=outer,quadrature_order=order)
                rows.append(dict(case=label,order=order,tip_node=int(data['node_ids'][d['tip']]),z_m=x[d['tip'],2],domain=domain_id,inner_m=inner,outer_m=outer,front_normalization_m=d['normalization_m'],J_N_m=J,elements=len(ids),quadrature_points=len(ids)*order**3,material_ids='1',max_jacobian_condition=fields['jac_condition'][ids].max(),minimum_scaled_jacobian=fields['scaled_jac_min'][ids].min(),domains='INDEPENDENT_ADJACENCY_CHECKED_Q_SUPPORT_NOT_NATIVE_CINT'))
        print(label,'order',order,'energy_err',abs(fields['energy'].sum()/data['native_energy'].sum()-1),'stress_err',stress_error,flush=True)
    return rows
def main():
    branch=HERE/'independent_runs';branch.mkdir(exist_ok=False);rows=[];exports=[]
    for family in ['I','II','III','I_II_III']:
        for level in range(3):
            label=f'{family}_L{level}_A02';out=branch/label
            rows.extend(run_case(PRIOR/'HOMOGENEOUS_BENCHMARK'/label,out,label));exports.append(dict(case=label,manifest=str((out/'manifest.json').relative_to(HERE)),sha256=sha(out/'fields.npz')))
            with (HERE/'INDEPENDENT_DOMAIN_J_RESULTS.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    save(HERE/'NATIVE_FIELD_EXPORT_MANIFEST.json',dict(utc=utc(),exports=exports))
if __name__=='__main__':main()
