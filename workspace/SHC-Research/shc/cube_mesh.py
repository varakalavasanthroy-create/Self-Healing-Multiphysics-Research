"""Deterministic conforming cubed-sphere tetrahedral verification template.

Regions are geometrical core/shell/matrix partitions. The first solver benchmark
assigns identical elastic properties to all regions (homogeneous patch limit).
It does NOT assign a solid shear modulus to real DCPD or validate a liquid core.
"""
from collections import Counter
import itertools
import math
import numpy as np
from shc.rve_geometry import CubicCapsule


def generate(geometry:CubicCapsule,angular:int,shell_layers:int):
    if type(angular) is not int or angular not in (4,8,12,16):raise ValueError('Reviewed even angular grids only')
    if type(shell_layers) is not int or not 3<=shell_layers<=6:raise ValueError('Three to six shell layers required')
    v=geometry.calculate();keys={};directions=[];triangles=[]
    def vertex(coordinate):
        key=tuple(coordinate)
        if key not in keys:keys[key]=len(directions);directions.append(np.asarray(key,dtype=float)/angular)
        return keys[key]
    for axis in range(3):
        other=[i for i in range(3) if i!=axis]
        for side in (-1,1):
            grid={}
            for i in range(angular+1):
                for j in range(angular+1):
                    p=[0,0,0];p[axis]=side*angular;p[other[0]]=2*i-angular;p[other[1]]=2*j-angular
                    grid[i,j]=vertex(p)
            for i in range(angular):
                for j in range(angular):
                    a,b,c,d=[grid[k] for k in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                    triangles.extend([tuple(sorted((a,b,c))),tuple(sorted((a,c,d)))])
    dirs=np.asarray(directions);dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    cube_radius=v['cell_side_m']/2/np.max(np.abs(dirs),axis=1)
    ri=v['inner_radius_m'];ro=v['outer_radius_m'];layers=[];regions=[]
    for fraction in (.35,.65,1.):layers.append(dirs*(ri*fraction));regions.append(3)
    for j in range(1,shell_layers+1):layers.append(dirs*(ri+(ro-ri)*j/shell_layers));regions.append(2)
    for fraction in (.1,.25,.5,.75,1.):
        layers.append(dirs*(ro+(cube_radius-ro)*fraction)[:,None]);regions.append(1)
    width=len(dirs);nodes=np.vstack([np.zeros((1,3)),*layers]);elements=[];materials=[]
    for a,b,c in triangles:elements.append((0,1+a,1+b,1+c));materials.append(3)
    for level in range(len(layers)-1):
        lo=1+level*width;hi=lo+width
        for a,b,c in triangles:
            elements.extend([(lo+a,lo+b,lo+c,hi+c),(lo+a,lo+b,hi+b,hi+c),(lo+a,hi+a,hi+b,hi+c)])
            materials.extend([regions[level+1]]*3)
    elements=np.asarray(elements,dtype=np.int64);materials=np.asarray(materials,dtype=np.int8)
    p=nodes[elements];det=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0])
    inverted=det<0;elements[inverted,1],elements[inverted,2]=elements[inverted,2].copy(),elements[inverted,1].copy()
    outer_start=1+(len(layers)-1)*width
    result={'nodes':nodes,'elements':elements,'materials':materials,
        'boundary_nodes':np.arange(outer_start,outer_start+width),
        'outer_triangles':np.asarray(triangles)+outer_start,
        'capsule_triangles':np.asarray(triangles)+1+(2+shell_layers)*width,
        'angular':angular,'shell_layers':shell_layers,'geometry':v}
    result['verification']=verify(result)
    return result


def verify(mesh):
    nodes=mesh['nodes'];elements=mesh['elements'];v=mesh['geometry'];p=nodes[elements]
    signed=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),p[:,3]-p[:,0])/6
    if not np.isfinite(nodes).all() or not np.isfinite(signed).all() or np.any(signed<=0):raise ValueError('Nonfinite/inverted/zero-volume element')
    if len(np.unique(elements))!=len(nodes):raise ValueError('Orphan node or missing connected region')
    edges=Counter(tuple(sorted(edge)) for tri in mesh['outer_triangles'] for edge in itertools.combinations(tri,2))
    if any(count!=2 for count in edges.values()):raise ValueError('Outer surface is not a closed manifold')
    faces=Counter(tuple(sorted(face)) for tet in elements for face in itertools.combinations(tet,3))
    if any(count not in (1,2) for count in faces.values()):raise ValueError('Nonmanifold tetrahedral mesh')
    exposed={face for face,count in faces.items() if count==1}
    if exposed!={tuple(sorted(t)) for t in mesh['outer_triangles']}:raise ValueError('Internal crack/gap or unmatched tetrahedral face')
    if not math.isclose(float(signed.sum()),v['cell_volume_m3'],rel_tol=2e-12):raise ValueError('Tetrahedra fail total cube-volume conservation')
    volume={str(region):float(signed[mesh['materials']==region].sum()) for region in (1,2,3)}
    if any(value<=0 for value in volume.values()):raise ValueError('Missing geometrical region')
    half=v['cell_side_m']/2;boundary=nodes[mesh['boundary_nodes']]
    if not np.all(np.isclose(np.max(np.abs(boundary),axis=1),half,rtol=2e-14,atol=0)):raise ValueError('Outer face is not the declared cube')
    capsule_error=abs((volume['2']+volume['3'])/v['capsule_volume_m3']-1)
    return {'passed':True,'nodes':len(nodes),'elements':len(elements),'all_signed_volumes_positive':True,
        'all_internal_faces_matched':True,'cell_volume_relative_error':abs(float(signed.sum())/v['cell_volume_m3']-1),
        'capsule_surface_volume_relative_error':capsule_error,
        'mesh_capsule_volume_fraction':(volume['2']+volume['3'])/v['cell_volume_m3'],
        'region_volume_m3':volume,'minimum_element_volume_m3':float(signed.min()),
        'scope':'Conforming piecewise-planar sphere approximation; geometric error reported, not hidden'}
