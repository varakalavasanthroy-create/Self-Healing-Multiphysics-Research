"""Sufficient orientation-independent virgin-gap certificate from native fields.

For every orthonormal local normal n, n.dot(jump)<=norm(jump). A quadratic
Bernstein convex hull bounds that vector norm over the complete triangle.
Subdivision tightens the bound without changing the native displacement field.
This certifies saved fields only, and does not qualify target material physics.
"""
from pathlib import Path
import json
import numpy as np
import read_composite_native as native
from prepare_composite_g01 import children
from ce_quadrature_coupon import shape

HERE=Path(__file__).resolve().parent
POINTS=np.vstack((np.eye(3),(np.eye(3)+np.roll(np.eye(3),-1,axis=0))/2))

def control(values):
    return np.vstack((values[:3],2*values[3:]-(values[:3]+np.roll(values[:3],-1,axis=0))/2))

def certify(values,onset,allowance):
    pending=[np.eye(3)];accepted=[];unresolved=0;max_depth=0
    stack=[(np.eye(3),0)]
    while stack:
        tri,depth=stack.pop();max_depth=max(max_depth,depth)
        bary=POINTS@tri
        evaluated=np.array([shape(x) for x in bary])@values
        bound=float(np.linalg.norm(control(evaluated),axis=1).max())
        if bound+allowance<onset:
            accepted.append(bound+allowance)
        elif depth==6 or np.linalg.norm(evaluated,axis=1).max()+allowance>=onset:
            unresolved+=1
        else:
            stack.extend((child@tri,depth+1) for child in children(1))
    return {'certified':unresolved==0,'uncertified_subtriangles':unresolved,
            'certified_vector_norm_upper_m':max(accepted) if accepted else None,
            'maximum_subdivision_depth':max_depth,'accepted_subtriangles':len(accepted)}

def main():
    from ansys.dpf import core as dpf
    from ansys.mapdl import reader
    # Reproduction and failure tests independent of the native fields.
    rng=np.random.default_rng(3941)
    bary=rng.dirichlet([1,1,1],size=200)
    weights=np.c_[bary*bary,2*bary[:,0]*bary[:,1],2*bary[:,1]*bary[:,2],2*bary[:,2]*bary[:,0]]
    values=rng.normal(size=(6,3))
    np.testing.assert_allclose(np.array([shape(x) for x in bary])@values,weights@control(values),atol=2e-15,rtol=1e-14)
    assert certify(np.ones((6,3))*1e-11,1e-10,2e-15)['certified']
    assert not certify(np.ones((6,3))*1e-9,1e-10,2e-15)['certified']
    server=dpf.start_local_server(ansys_path='C:/Program Files/ANSYS Inc/v261',
        config=dpf.AvailableServerConfigs.InProcessServer,as_global=False)
    rows=[]
    for n in (16,64):
        report=native.read_json(HERE/f'G01_COMPOSITE{n}_NATIVE_READBACK.json')
        plan=native.read_json(native.NATIVE.with_name(f'G01_COMPOSITE{n}')/native.PLAN)
        rst=next(Path(x['path']) for x in report['sources'] if x['path'].endswith(f'G01_Composite{n}_Equilibrium_files/dp0/SYS-1/MECH/file.rst'))
        pin=next(x for x in report['sources'] if Path(x['path'])==rst)
        assert native.sha(rst)==pin['sha256']
        saved=reader.read_binary(rst)
        # The certificate covers the retained 881 parent traces. Composite
        # children add integration only, so their count cannot define this map.
        parent_plan=native.read_json(native.SOURCE/native.PLAN)
        assert plan['parent_native_RST_sha256']==native.sha(native.OLD_NATIVE/'G01_Mode_I_Matched_Refinement_files/dp0/SYS-1/MECH/file.rst')
        ids,lo,hi,*_=native.source_geometry(parent_plan)
        assert len(ids)==report['parent_cohesive_facets']==881
        xyz=np.full((saved.mesh.nnum.max()+1,3),np.nan);xyz[saved.mesh.nnum]=saved.mesh.nodes;xyz[0]=0
        mapping=native.read_json(rst.parents[4]/'COMPOSITE_DEPENDENT_NODES.json')
        model=dpf.Model(str(rst),server=server)
        for state in range(1,6):
            u,_=native.displacement(model,state,xyz,mapping,2e-15)
            jump=u[hi]-u[lo]
            out=[certify(v,report['frozen_onset_opening_m'],2e-15) for v in jump]
            rows.append({'children':n,'saved_set':state,'all_parent_faces_certified':all(x['certified'] for x in out),
                'uncertified_subtriangles':sum(x['uncertified_subtriangles'] for x in out),
                'largest_certified_norm_upper_m':max(x['certified_vector_norm_upper_m'] or 0 for x in out),
                'max_subdivision_depth':max(x['maximum_subdivision_depth'] for x in out),
                'source_rst':pin,'onset_m':report['frozen_onset_opening_m'],'arithmetic_allowance_m':2e-15})
    output={'status':'ORIENTATION_INDEPENDENT_SUFFICIENT_SAVED_FIELD_CERTIFICATE',
        'synthetic_reproduction_and_rejection_tests_passed':True,'states':rows,
        'all_saved_parent_fields_certified':all(x['all_parent_faces_certified'] for x in rows),
        'scope':'A sufficient local-normal opening bound for the retained Mode I dominated law. No new physical admission.'}
    with (HERE/'WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json').open('x',encoding='utf8') as f:json.dump(output,f,indent=2)
    print(json.dumps(output,indent=2))

if __name__=='__main__':main()
