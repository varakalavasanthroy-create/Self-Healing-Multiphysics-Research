"""Exact affine spherical octants: exporter diagnostic, not a new physical model."""
import sys,json,math
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def octants(axes):
    o=gmsh.model.occ;r=.09;out=[]
    for lo,hi in [(-math.pi/2,0),(0,math.pi/2)]:
        for j in range(4):
            v=[(3,o.addSphere(0,0,0,r,angle1=lo,angle2=hi,angle3=math.pi/2))]
            o.rotate(v,0,0,0,0,0,1,j*math.pi/2)
            o.dilate(v,0,0,0,*[a/r for a in axes]);out+=v
    return out

if __name__=='__main__':
    dest=BASE/'cad/octant_probe_01';dest.mkdir(exist_ok=False);rows=[]
    for kind,axes in [('prolate',[.09/math.sqrt(1.3)]*2+[.117]),('oblate',[.108,.108,.09/1.44])]:
        gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1);gmsh.option.setString('Geometry.OCCTargetUnit','MM');o=gmsh.model.occ
        vs=octants(axes);o.synchronize();before=[o.getMass(3,t) for dim,t in vs];exact=4*math.pi*math.prod(axes)/3
        gmsh.write(str(dest/f'{kind}.step'));gmsh.clear();o.importShapes(str(dest/f'{kind}.step'));o.synchronize();after=[o.getMass(3,t) for dim,t in gmsh.model.getEntities(3)]
        rows.append({'shape':kind,'before':before,'after':after,'exact':exact,'source_error':sum(before)/exact-1,'roundtrip_error':sum(after)/sum(before)-1});gmsh.finalize()
    (dest/'checks.json').write_text(json.dumps(rows,indent=2));print(rows)
