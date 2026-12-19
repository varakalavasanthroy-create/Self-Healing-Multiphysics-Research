"""Verified CAD primitives; millimetres, not material-property assignments."""
import math
import gmsh

def affine_ellipsoid_octants(axes):
    """Exact affine sphere map; eight adjacent solid octants, no faceting.

    (x/a)^2+(y/b)^2+(z/c)^2=1. The reference radius is an internal
    construction scale; final semiaxes are exactly the supplied CAD lengths.
    """
    if len(axes)!=3 or any(not math.isfinite(a) or a<=0 for a in axes):
        raise ValueError('Require three finite positive semiaxes in mm')
    o=gmsh.model.occ;reference_radius=.09;volumes=[]
    for lo,hi in [(-math.pi/2,0),(0,math.pi/2)]:
        for quadrant in range(4):
            piece=[(3,o.addSphere(0,0,0,reference_radius,angle1=lo,angle2=hi,angle3=math.pi/2))]
            o.rotate(piece,0,0,0,0,0,1,quadrant*math.pi/2)
            o.dilate(piece,0,0,0,*[a/reference_radius for a in axes]);volumes+=piece
    return volumes
