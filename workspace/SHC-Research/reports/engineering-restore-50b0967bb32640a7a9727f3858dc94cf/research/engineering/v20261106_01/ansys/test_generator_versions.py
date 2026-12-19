import math
from pathlib import Path
import tempfile
import unittest
from generate_cases_v2 import repair_headers
from generate_cases_v3 import fixed_inner_mesh

class GeneratorTests(unittest.TestCase):
    def test_header_roundtrip(self):
        header='element,material,sxx_Pa,syy_Pa,szz_Pa,sxy_Pa'
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'case.inp';p.write_text("*VWRITE,'"+header+"'\n%C\n")
            repair_headers(p);lines=p.read_text().splitlines()
            parts=lines[0][len('*VWRITE,'):].split(',') # fields contain commas: use quoted chunks instead
            import re
            chunks=re.findall("'([^']*)'",lines[0]);self.assertEqual(''.join(chunks),header)
            self.assertTrue(all(len(x)<=24 for x in chunks));self.assertEqual(lines[1],'%C'*len(chunks))
    def test_domain_retains_all_inner_nodes_and_elements(self):
        a,b=17.76e-6,20.14e-6
        n0,e0,_,w0=fixed_inner_mesh(a,b,20*b,12,24,32)
        for factor in [40,80]:
            n,e,outer,w=fixed_inner_mesh(a,b,factor*b,12,24,32)
            self.assertEqual({i:n[i] for i in n0},n0);self.assertEqual(e[:len(e0)],e0);self.assertEqual(w,w0)
            self.assertTrue(all(math.isclose(math.hypot(*n[i]),factor*b,rel_tol=1e-12) for i in outer))
            for mat,ids in e:
                pts=[n[i] for i in ids[:4]]
                area=sum(pts[i][0]*pts[(i+1)%4][1]-pts[(i+1)%4][0]*pts[i][1] for i in range(4))/2
                self.assertGreater(area,0)
    def test_unreviewed_small_domain_rejected(self):
        with self.assertRaises(ValueError):fixed_inner_mesh(17.76e-6,20.14e-6,10*20.14e-6,4,12,16)

if __name__=='__main__':unittest.main()
