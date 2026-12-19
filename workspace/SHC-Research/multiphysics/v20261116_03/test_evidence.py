import unittest,numpy as np
from evidence_transfer import topology
class EvidenceTests(unittest.TestCase):
 def test_connected_and_disconnected(self):
  p=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1],[0,0,-1]],float)
  r=topology(p,[[0,1,2,3],[0,2,1,4]],[0],[1]);self.assertTrue(r['core_to_crack_connected']);self.assertTrue(r['closed_manifold_boundary'])
  p2=np.vstack([p[:4],p[:4]+3]);r=topology(p2,[[0,1,2,3],[4,5,6,7]],[0],[1]);self.assertFalse(r['core_to_crack_connected']);self.assertEqual(r['components'],2)
 def test_touching_vertex_is_not_flow_connection(self):
  p=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1],[-1,0,0],[0,-1,0],[0,0,2]],float)
  r=topology(p,[[0,1,2,3],[0,4,5,6]],[0],[1]);self.assertFalse(r['core_to_crack_connected'])
 def test_inverted(self):
  with self.assertRaises(ValueError):topology([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],[[0,2,1,3]],[0],[0])
 def test_nonmanifold(self):
  p=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1],[0,0,2],[0,0,3]],float)
  with self.assertRaises(ValueError):topology(p,[[0,1,2,3],[0,1,2,4],[0,1,2,5]],[0],[1])
if __name__=='__main__':unittest.main(verbosity=2)
