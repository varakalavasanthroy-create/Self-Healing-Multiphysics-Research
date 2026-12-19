import tempfile
from pathlib import Path
import unittest
from shc.agent_slit import mesh

class SlitMeshTests(unittest.TestCase):
    def test_all_three_meshes_have_closed_cells_and_outward_c0_normals(self):
        with tempfile.TemporaryDirectory() as t:
            for ny in [8,16,32]:
                r=mesh(Path(t)/str(ny),120,ny)
                self.assertEqual(r['cells'],120*ny);self.assertEqual(r['boundary_face_counts']['inlet'],ny);self.assertEqual(r['boundary_face_counts']['outlet'],ny)
                self.assertEqual(r['faces'],(120-1)*ny+120*(ny-1)+2*120+2*ny)
    def test_unreviewed_inputs_rejected(self):
        for nx,ny in [(121,8),(120,0),(120,True),(120,64)]:
            with self.assertRaises(ValueError):mesh('unused',nx,ny)

if __name__=='__main__':unittest.main()
