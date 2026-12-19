"""Read actual RST topology without launching or changing a solver.

The radial sets remain independent reconstructions: this does not assert that
their integration weights or membership match the private CINT implementation.
Coordinates are SI by the explicit input deck; the RST unit flag is user-defined.
"""
import csv,json
import numpy as np
from ansys.mapdl import reader
from run import HERE,save
from integrity import sha

def main():
    records=[]
    for folder in sorted((HERE/'HOMOGENEOUS_BENCHMARK').glob('*_A02')):
        m=json.loads((folder/'manifest.json').read_text())
        execution=json.loads((folder/'execution.json').read_text())
        assert sha(folder/'crack.rst')==execution['hashes']['crack.rst']
        r=reader.read_binary(folder/'crack.rst')
        nodes={int(n):xyz for n,xyz in zip(r.mesh.nnum,r.mesh.nodes)}
        expected={int(n):np.array(v[:3]) for n,v in m['nodes'].items()}
        assert set(nodes)==set(expected)
        coordinate_error=max(float(np.linalg.norm(nodes[n]-expected[n])) for n in nodes)
        assert coordinate_error<1e-15
        front=sorted(map(int,r.mesh.node_components['CRACK_FRONT']),key=lambda n:nodes[n][2])
        assert set(front)=={int(n) for n,v in m['nodes'].items() if v[3]==0}
        elements={int(e[8]):{'mat':int(e[0]),'type':int(e[1]),'nodes':list(map(int,e[10:]))} for e in r.mesh.elem}
        assert len(elements)==len(r.mesh.enum)
        assert {e['mat'] for e in elements.values()}=={1}
        diag=HERE/'FRACTURE_DOMAIN_DIAGNOSTICS'/folder.name.replace('_A02','')
        with (diag/'native_front.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['node_id','x_m','y_m','z_m','provenance'])
            for n in front:w.writerow([n,*nodes[n],'NATIVE_RST_NODE_COMPONENT'])
        with (diag/'native_elements.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['element_id','material_id','element_type','node_ids'])
            for eid,e in sorted(elements.items()):w.writerow([eid,e['mat'],e['type'],' '.join(map(str,e['nodes']))])
        count=0
        with (diag/'independent_radial_domains.csv').open() as f:
            for row in csv.DictReader(f):
                eid=int(row['element_id']);assert eid in elements
                e=elements[eid];assert e['mat']==int(row['material_id'])
                tip=int(row['tip_node']);c=int(row['contour'])
                xyz=np.array([nodes[n] for n in e['nodes']])
                limit=m['radius_m']*(min(c,m['radial_cells'])/m['radial_cells'])**2
                assert np.max(np.linalg.norm(xyz[:,:2],axis=1))<=limit+1e-15
                assert np.max(abs(xyz[:,2]-nodes[tip][2]))<=m['depth_m']/m['front_cells']+1e-15
                count+=1
        records.append({'case':folder.name,'nodes':len(nodes),'elements':len(elements),
            'front_nodes':len(front),'max_native_vs_deck_coordinate_error_m':coordinate_error,
            'native_materials':[1],'reconstruction_rows_checked':count,
            'reconstructed_radial_and_axial_bounds':'PASS',
            'native_CINT_domain_identity':'BLOCKED','source_rst_sha256':sha(folder/'crack.rst')})
    assert len(records)==12
    save(HERE/'FRACTURE_DOMAIN_DIAGNOSTICS/NATIVE_TOPOLOGY_CHECK.json',records)
    print('12 native RST meshes/fronts/materials and reconstructed-set geometric bounds checked; CINT identity remains BLOCKED')
if __name__=='__main__':main()
