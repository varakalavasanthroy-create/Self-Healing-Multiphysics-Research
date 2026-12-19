"""Explicit scope guards and QUAD4 traction integration; no solver calls.
Pa,m -> N. These checks do not qualify a physical model by themselves.
"""
import numpy as np
from decimal import Decimal
from forensic import N,D,PTS,norms

def quad_force(x,p,status=None,normal=np.array([0.,1.,0.]),order=2):
    x=np.asarray(x,float);p=np.asarray(p,float)
    if x.shape!=(4,3) or p.shape!=(4,) or order!=2:raise ValueError('Unsupported QUAD4 rule/fields')
    if not np.isfinite(x).all() or not np.isfinite(p).all() or np.min(p)<0:raise ValueError('Invalid pressure field')
    normal=np.asarray(normal,float)
    if not np.isclose(np.linalg.norm(normal),1):raise ValueError('Normal must be a unit vector')
    if status is not None and any(s not in (2,3) and v>0 for s,v in zip(status,p)):raise ValueError('Unmatched contact status')
    force=np.zeros(3);nodal=np.zeros((4,3));area=0.
    for (a,b),v in zip(PTS,p):
        j=x.T@D(a,b);jac=np.cross(j[:,0],j[:,1]);w=np.linalg.norm(jac)
        if w<=0 or np.dot(jac,normal)<=0:raise ValueError('Invalid Jacobian/normal orientation')
        force+=v*jac;nodal+=N(a,b)[:,None]*v*jac;area+=w
    return force,nodal,area

def checked_area(weights,physical_area):
    w=np.asarray(weights,float)
    if (w<=0).any() or not np.isfinite(w).all() or not np.isclose(w.sum(),physical_area,rtol=1e-12,atol=1e-30):raise ValueError('Wrong physical area weights')
    return w

def correspondence(actual,claimed,tol=1e-12):
    if np.asarray(actual).shape!=np.asarray(claimed).shape or np.max(abs(np.asarray(actual)-claimed))>tol:raise ValueError('Incorrect physical sample location')

def result_time(value,required=1.):
    if value!=required:raise ValueError('Wrong result time')

def target_id(value,method):
    if method!='native_GET_integer_decimal' or not isinstance(value,str):raise ValueError('ID precision/provenance not guaranteed')
    d=Decimal(value)
    if d!=d.to_integral_value() or d<1:raise ValueError('Noninteger target ID')
    return int(d)

def target_matches(value,expected,method='native_GET_integer_decimal'):
    if target_id(value,method)!=expected:raise ValueError('Contact and target misassociation')

def common_domain(xa,xb,mask=None):
    correspondence(xa,xb)
    if mask is not None and not np.asarray(mask,bool).all():raise ValueError('Full-patch edge masking forbidden')

def conservative_map(matrix,oldarea,newarea):
    m=np.asarray(matrix,float)
    if (m<0).any() or not np.allclose(m.sum(axis=1),1,rtol=1e-12,atol=1e-14) or not np.allclose(np.asarray(newarea)@m,oldarea,rtol=1e-12,atol=1e-14):raise ValueError('Nonconservative pressure mapping')

def vector_agreement(a,b,tol=1e-6):
    a=np.asarray(a,float);b=np.asarray(b,float)
    if not np.isfinite(a).all() or not np.isfinite(b).all() or np.linalg.norm(a-b)>tol*max(np.linalg.norm(a),1e-30):raise ValueError('Force sign/vector projection mismatch')

def native_convergence(exitcode,errors,final_time,substeps,source_hash):
    if exitcode!=0 or errors!=0 or final_time!=1 or substeps!=6 or len(source_hash)!=64:raise ValueError('Unsupported convergence claim')

def mesh_valid(jacobians,geometry_same,criteria_same,levels):
    if min(jacobians)<=0 or not geometry_same or not criteria_same or levels<3:raise ValueError('Invalid or incomplete mesh convergence evidence')

def gate(criteria):
    if not criteria:return 'BLOCKED'
    v=list(criteria.values())
    if any(a not in ['PASS','REJECTED','BLOCKED','CONDITIONAL'] for a in v):raise ValueError('Unsupported admission status')
    for a in ['REJECTED','BLOCKED','CONDITIONAL']:
        if a in v:return a
    return 'PASS'

def pressure_gate(a,b):
    v=norms(np.asarray(a),np.asarray(b))
    return gate({k:'PASS' if np.isfinite(x) and x<=.05 else 'REJECTED' for k,x in v.items()})

def energy_record(values):
    if values is None or len(values)<12:raise ValueError('Separate DENE record not present; no zero substitution')
    return values[11]
