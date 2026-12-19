"""Rectangular cell-centre indexing robust to floating-point row jitter."""
import numpy as np
def order(xyz,nx,ny,length=4e-4,height=1e-5):
    xyz=np.asarray(xyz);dx=length/nx;dy=height/ny
    if xyz.shape not in ((nx*ny,2),(nx*ny,3)) or not np.isfinite(xyz).all():raise ValueError('Invalid centroids')
    ix=np.rint(xyz[:,0]/dx-.5).astype(int);iy=np.rint(xyz[:,1]/dy-.5).astype(int)
    if (ix<0).any() or (ix>=nx).any() or (iy<0).any() or (iy>=ny).any():raise ValueError('Outside grid')
    if np.max(np.abs(xyz[:,0]-(ix+.5)*dx))>dx*1e-7 or np.max(np.abs(xyz[:,1]-(iy+.5)*dy))>dy*1e-7:raise ValueError('Not a regular rectangular cell grid')
    flat=iy*nx+ix
    if len(np.unique(flat))!=nx*ny:raise ValueError('Missing/duplicate grid cells')
    return np.argsort(flat)
