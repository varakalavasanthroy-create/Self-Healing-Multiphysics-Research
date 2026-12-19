"""Independent small-strain homogeneous FE-interpolant domain J in SI.

No analytical fields or native CINT values enter this calculation. It supports
HEX8 and its documented straight six-node prism degeneration. Enhanced-strain
internal DOFs are NOT reconstructed. Curved fronts/anisotropy/contact rejected.
Tensor convention G[k,i]=du_k/dx_i, sigma[k,j], P[i,j]=W*I[i,j]-G[k,i]*sigma[k,j].
J=-integral(P[i,j]*extension[i]*q_,j dV)/integral(q_front ds).
"""
import numpy as np
from numpy.polynomial.legendre import leggauss
from itertools import product
from collections import defaultdict,deque

SIGNS=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float)
FACES=[[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def shape(xi):
    xi=np.atleast_2d(xi);a=1+xi[:,None,:]*SIGNS[None,:,:]
    N=np.prod(a,axis=2)/8
    D=np.empty((len(xi),8,3))
    for j in range(3):D[:,:,j]=SIGNS[:,j]*np.prod(a[:,:,[k for k in range(3) if k!=j]],axis=2)/8
    return N,D
def quadrature(order):
    if order not in [2,3,4]:raise ValueError('Supported Gaussian orders:2,3,4')
    x,w=leggauss(order);ids=list(product(range(order),repeat=3))
    return np.array([[x[i] for i in a] for a in ids]),np.array([np.prod([w[i] for i in a]) for a in ids])
def hooke(G,E,nu):
    if not np.isfinite(E) or E<=0 or not np.isfinite(nu) or not -1<nu<.5:raise ValueError('Invalid isotropic material')
    eps=(G+np.swapaxes(G,-1,-2))/2
    mu=E/(2*(1+nu));lam=E*nu/((1+nu)*(1-2*nu))
    stress=2*mu*eps+lam*np.trace(eps,axis1=-2,axis2=-1)[...,None,None]*np.eye(3)
    W=.5*np.sum(stress*eps,axis=(-1,-2))
    return eps,stress,W
def validate_mesh(x,u,conn,material,etype):
    if x.ndim!=2 or x.shape[1]!=3 or u.shape!=x.shape or not np.isfinite(x).all() or not np.isfinite(u).all():raise ValueError('Missing/nonfinite native fields')
    if conn.ndim!=2 or conn.shape[1]!=8 or conn.min()<0 or conn.max()>=len(x):raise ValueError('Corrupted HEX8 connectivity')
    if len(material)!=len(conn) or set(material)!={1}:raise ValueError('Homogeneous material1 required')
    if set(etype)!={185}:raise ValueError('Unsupported element family/order')
    for row in conn:
        if len(set(row))==8:continue
        if len(set(row))!=6 or row[2]!=row[3] or row[6]!=row[7]:raise ValueError('Unsupported degeneration')
def evaluate(x,u,conn,material,etype,E,nu,order=3):
    validate_mesh(x,u,conn,material,etype)
    pts,weights=quadrature(order);N,D=shape(pts)
    xe=x[conn];ue=u[conn]
    jac=np.einsum('eai,qaj->eqij',xe,D)
    det=np.linalg.det(jac)
    if not np.isfinite(det).all() or np.min(det)<=0:raise ValueError('Nonpositive/degenerate Jacobian')
    inv=np.linalg.inv(jac);grad=np.einsum('qaj,eqjk->eqak',D,inv)
    G=np.einsum('eai,eqaj->eqij',ue,grad)
    eps,stress,W=hooke(G,E,nu);dv=det*weights[None,:]
    vol=dv.sum(axis=1)
    return dict(N=N,grad=grad,G=G,eps=eps,stress=stress,W=W,dv=dv,volume=vol,
        energy=np.sum(W*dv,axis=1),stress_mean=np.einsum('eqij,eq->eij',stress,dv)/vol[:,None,None],
        det_min=det.min(axis=1),jac_condition=np.linalg.cond(jac).max(axis=1),
        scaled_jac_min=(det/np.prod(np.linalg.norm(jac,axis=2),axis=2)).min(axis=1),order=order)
def face_graph(conn):
    faces=defaultdict(list)
    for eid,row in enumerate(conn):
        for f in FACES:
            face=tuple(sorted(set(map(int,row[f]))))
            if len(face)>=3:faces[face].append(eid)
    if any(len(v)>2 for v in faces.values()):raise ValueError('Nonmanifold solid face connectivity')
    graph=[set() for _ in conn]
    for ids in faces.values():
        if len(ids)==2:graph[ids[0]].add(ids[1]);graph[ids[1]].add(ids[0])
    return graph,faces
def normalize_front(x,front,normal,extension):
    f=np.asarray(front,int)
    if len(f)<3 or len(set(f))!=len(f) or f.min()<0 or f.max()>=len(x):raise ValueError('Invalid crack front')
    e=np.asarray(extension,float);n=np.asarray(normal,float)
    if not np.allclose([np.linalg.norm(e),np.linalg.norm(n)],[1,1],atol=1e-12) or abs(e@n)>1e-12:raise ValueError('Invalid local basis')
    t=np.cross(e,n);s=x[f]@t
    f=f[np.argsort(s)];s=x[f]@t
    if np.any(np.diff(s)<=0) or np.max(np.linalg.norm((x[f]-x[f[0]])-np.outer(s-s[0],t),axis=1))>1e-12:raise ValueError('Only straight ordered front supported')
    return f,s,t
def domain(x,conn,front,index,rin,rout,normal=(0,1,0),extension=(1,0,0),graph=None):
    front,s,t=normalize_front(x,front,normal,extension)
    if index<=0 or index>=len(front)-1:raise ValueError('End-front support rejected')
    if not 0<=rin<rout or not np.isfinite([rin,rout]).all():raise ValueError('Invalid domain extents')
    center=x[front[index]];delta=x-center
    rho=np.linalg.norm(delta-np.outer(delta@t,t),axis=1)
    axial=x@t;a,b,c=s[index-1:index+2]
    hat=np.where(axial<=b,(axial-a)/(b-a),(c-axial)/(c-b));hat=np.clip(hat,0,1)
    q=np.clip((rout-rho)/(rout-rin),0,1)*hat
    active=np.flatnonzero(np.max(q[conn],axis=1)>1e-13)
    if not len(active):raise ValueError('Empty domain')
    if graph is None:graph,faces=face_graph(conn)
    else:faces=graph[1];graph=graph[0]
    selected=set(map(int,active));seen={int(active[0])};todo=deque(seen)
    while todo:
        for other in graph[todo.popleft()]&selected-seen:seen.add(other);todo.append(other)
    if seen!=selected:raise ValueError('Disconnected integration domain')
    # External noncrack faces may not carry positive q. The only permitted
    # free boundary here is the planar traction-free crack behind the front.
    for face,ids in faces.items():
        if len(ids)!=1 or ids[0] not in selected or max(q[list(face)])<=1e-12:continue
        coords=x[list(face)];d=coords-center
        is_crack=np.max(abs(d@np.asarray(normal)))<1e-12 and np.max(d@np.asarray(extension))<=1e-12
        if not is_crack:raise ValueError('Positive q intersects external/noncrack boundary')
    return dict(q=q,active=active,normalization_m=(c-a)/2,tip=int(front[index]),center=center,
        extension=np.asarray(extension,float),tangent=t,inner_m=rin,outer_m=rout)
def integrate(fields,conn,d):
    for key in ['G','stress','W','dv']:
        if not np.isfinite(fields[key]).all():raise ValueError('Nonfinite reconstructed integration field')
    ids=d['active'];qnodes=d['q'][conn[ids]]
    qgrad=np.einsum('ea,eqaj->eqj',qnodes,fields['grad'][ids])
    direction=d['extension'];du_dir=np.einsum('eqki,i->eqk',fields['G'][ids],direction)
    flux=np.einsum('eqkj,eqk->eqj',fields['stress'][ids],du_dir)-fields['W'][ids,:,None]*direction
    densities=np.einsum('eqj,eqj->eq',flux,qgrad)
    raw=np.sum(densities*fields['dv'][ids],axis=1)
    J=raw.sum()/d['normalization_m']
    if not np.isfinite(J):raise ValueError('Nonfinite J')
    # Negative extension tests intentionally return signed configurational force.
    return float(J),raw/d['normalization_m'],qnodes,qgrad
