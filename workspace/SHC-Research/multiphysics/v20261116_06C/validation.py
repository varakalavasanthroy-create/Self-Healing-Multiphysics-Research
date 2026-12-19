"""Fail-closed numerical checks shared by evidence assessment and adverse tests."""
import numpy as np
from common import sha
def require(condition,message):
 if not condition:raise ValueError(message)
def time_check(t):require(np.isfinite(t) and abs(t-1)<1e-12,'Wrong result time')
def target_check(actual,expected):require(actual==expected,'Wrong target association')
def normal_check(n):require(np.allclose(n,[0,1,0],rtol=0,atol=1e-12),'Reversed/invalid reference normal')
def pairing_check(a,b):require(np.asarray(a).shape==(4,3) and np.asarray(b).shape==(4,3) and np.max(np.linalg.norm(np.asarray(a)-b,axis=1))<1e-12,'Wrong initial face pairing')
def point_check(pressure,gap,penetration,unit='Pa',status=2):
 require(unit=='Pa','Pressure units not SI');require(np.isfinite([pressure,gap,penetration]).all(),'Missing contact fields')
 require(pressure>=-34,'Negative normal pressure');require(gap>=-1.5625e-9,'Excessive penetration')
 require(abs(gap+penetration)<1e-12,'Inconsistent penetration convention')
 require(not (gap>1.5625e-9 and pressure>34),'Pressure across open gap')
 require(status in [0,1,2,3] and not(status in [0,1] and pressure>34),'Inconsistent contact status')
def units_check(native,scale,physical):require(scale>0 and abs(native*scale/physical-1)<1e-5,'Wrong force conversion')
def jac_check(j):require(np.isfinite(j) and j>0,'Inverted/invalid Jacobian')
def spatial_check(a,b):
 a=np.asarray(a);b=np.asarray(b);require(a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all(),'Invalid pressure field')
 require(np.linalg.norm(a-b)/np.linalg.norm(b)<=.05,'Spatial pressure not converged')
def force_check(a,b):require(abs(a/b-1)<=.05,'Unbalanced integrated contact forces')
def work_check(a,b):require(a>0 and abs(a-b)/a<=.01,'Work inconsistency')
def convergence_check(count,errors):require(count>0 and errors==0,'Missing/failed native convergence')
def file_check(path,digest):require(path.is_file() and sha(path)==digest,'Missing/corrupted evidence')
def promotion_check(capsule=False,rupture=False,CFD=False):require(not(capsule or rupture or CFD),'Unauthorized scientific promotion')
