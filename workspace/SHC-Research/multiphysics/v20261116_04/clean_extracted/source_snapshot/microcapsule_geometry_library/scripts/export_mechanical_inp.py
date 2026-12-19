"""Export real tetrahedra to Abaqus INP for Mechanical External Model review.

Counts are round-tripped in Gmsh, NOT a claim of an ANSYS import test.
"""
import json,sys
import numpy as np
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/'vendor'))
import gmsh

def count():
    types,ids,_=gmsh.model.mesh.getElements(3)
    return sum(len(x) for t,x in zip(types,ids) if t==4)

def parse(path):
    nodes={};cells=[];sets={};mode=None;key=None
    for line in path.read_text().splitlines():
        line=line.strip()
        if not line or line.startswith('**'):continue
        if line.startswith('*'):
            header=line.upper();mode=None
            if header=='*NODE':mode='node'
            elif header.startswith('*ELEMENT'):
                if 'C3D4' not in header:raise ValueError('Unexpected non-tetrahedral elements')
                mode='element'
            elif header.startswith('*ELSET'):
                key=header.split('ELSET=')[1].split(',')[0];sets[key]=[];mode='set'
            continue
        fields=[v.strip() for v in line.split(',') if v.strip()]
        if mode=='node':nodes[int(fields[0])]=list(map(float,fields[1:]))
        elif mode=='element':cells.append(list(map(int,fields[1:])))
        elif mode=='set':sets[key].extend(map(int,fields))
    return nodes,np.asarray(cells),sets

def canonical(conn):
    conn=np.sort(np.asarray(conn,dtype=np.int64),axis=1)
    return conn[np.lexsort(conn.T[::-1])]

def main():
    rows=[]
    for i in range(1,13):
        cid=f'G{i:02d}';src=BASE/'meshes'/cid/f'{cid}_Mechanical_solid_coarse.msh';dest=BASE/'mechanical'/cid/f'{cid}_ElasticMesh_coarse.inp'
        if not src.exists():rows.append({'case':cid,'status':'BLOCKED_MISSING_MESH'});continue
        gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);gmsh.option.setNumber('General.NumThreads',1)
        try:
            gmsh.open(str(src));before=count();types,_,connections=gmsh.model.mesh.getElements(3)
            expected=np.concatenate([np.asarray(c).reshape(-1,4) for typ,c in zip(types,connections) if typ==4]);ntags,xyz,_=gmsh.model.mesh.getNodes();xyz=np.asarray(xyz).reshape(-1,3)
            gmsh.option.setNumber('Mesh.SaveAll',0)
            gmsh.option.setNumber('Mesh.SaveGroupsOfElements',1);gmsh.option.setNumber('Mesh.SaveGroupsOfNodes',1)
            # Retain the already exported file, if present; independently inspect its text.
            if not dest.exists():gmsh.write(str(dest))
            nodes,conn,sets=parse(dest);after=len(conn)
            max_error=max(np.linalg.norm(xyz[i]-nodes[int(t)]) for i,t in enumerate(ntags))
            passed=bool(before==after and before>0 and np.array_equal(canonical(expected),canonical(conn)) and max_error<1e-12)
            rows.append({'case':cid,'tetrahedra_before':before,'tetrahedra_after':after,'independent_text_parse_connectivity_pass':passed,'max_node_coordinate_error_mm':float(max_error),'material_region_ELSETs':{k:len(sets.get(k,[])) for k in ['CAPSULE_CORE','CAPSULE_SHELL','MATRIX_EPOXY']},'actual_ANSYS_import':'UNTESTED','Gmsh_INP_reimport':'UNSUPPORTED_SYNTAX; see preserved failure log','purpose':'Mechanical External Model import candidate: C3D4 tetrahedra, units mm, ELSET material map; no cohesive crack topology or constitutive laws','file':str(dest.relative_to(BASE))})
        except Exception as e:rows.append({'case':cid,'status':'FAILED','reason':str(e)})
        finally:gmsh.finalize()
    (BASE/'validation/mechanical_inp_roundtrip.json').write_text(json.dumps(rows,indent=2));print(rows)
if __name__=='__main__':main()
