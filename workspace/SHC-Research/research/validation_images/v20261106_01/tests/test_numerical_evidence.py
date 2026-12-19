import csv
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tempfile
import unittest
import numpy as np

PACKAGE=Path(__file__).resolve().parents[1];ROOT=PACKAGE.parents[2]
sys.path.insert(0,str(PACKAGE/'scripts'))
from fluent_slit import mesh,aperture
from postprocess_evidence import native_cases,capsule_check

class NumericalEvidenceTests(unittest.TestCase):
    def test_fluent_mesh_topology(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'m.msh';m=mesh(p,12,8,100e-6,2e-6);s=p.read_text()
            self.assertEqual(m['nodes']-m['faces']+m['cells'],1)
            sections=re.findall(r'\(13 \(([0-9a-f]+) [^)]*\)\(\n(.*?)\n\)\)',s,re.S)
            count=np.zeros(m['cells'],dtype=int)
            for _,body in sections:
                for line in body.splitlines():
                    a,b,c,d=[int(x,16) for x in line.split()];self.assertGreater(c,0);self.assertNotEqual(a,b)
                    count[c-1]+=1
                    if d:count[d-1]+=1
            self.assertTrue(np.all(count==4))
            self.assertAlmostEqual(m['cell_area_m2']*m['cells'],100e-6*2e-6,places=23)
    def test_invalid_mesh_domain_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):mesh(Path(folder)/'m',12,8,0,2e-6)
    def test_fe_aperture_traceable_and_open(self):
        a=aperture();self.assertGreater(a['aperture_m'],0)
        source=ROOT/a['source_result'];self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),a['source_sha256'])
        E=3.4e9/(1-.35**2);expected=8*421300/E*math.sqrt(a['source_r_m']/(2*math.pi))
        self.assertLess(abs(a['aperture_m']-expected)/expected,.02)
    def test_combined_field_matches_old_superposition(self):
        r=capsule_check(native_cases()['capsule']);self.assertLess(r['stress_combined_vs_superposition_relative_L2'],1e-7)
    def test_actual_rst_matches_csv(self):
        from ansys.mapdl import reader
        folder,_=native_cases()['capsule'];r=reader.read_binary(folder/'capsule.rst');ids,u=r.nodal_solution(0)
        with (folder/'combined_displacement.csv').open() as f:rows={int(float(x['node'])):x for x in csv.DictReader(f)}
        expected=np.array([[float(rows[int(n)]['ux_m']),float(rows[int(n)]['uy_m'])] for n in ids])
        self.assertLess(np.linalg.norm(u[:,:2]-expected)/np.linalg.norm(expected),1e-11)
    def test_independent_matlab_literature_arithmetic(self):
        files=list((PACKAGE/'reports').glob('matlab_literature_*/literature_gel_checks.json'));self.assertTrue(files)
        r=json.loads(files[-1].read_text())['result'];R=8.31446261815324
        Ea=R*math.log(3000/300)/(1/313.15-1/333.15);pred=3000*math.exp(Ea/R*(1/323.15-1/313.15))
        self.assertAlmostEqual(r['estimatedEa_J_mol'],Ea,places=7);self.assertAlmostEqual(r['heldOutPredicted_s'],pred,places=8)
        self.assertIsNone(r['alpha']);self.assertGreater(r['heldOutRelativeError'],.5)
    def test_primary_paper_hash_and_equation(self):
        log=json.loads((PACKAGE/'sources/ADDITIONAL_SOURCE_FETCH_LOG.json').read_text());row=next(r for r in log if r['name']=='ACS2025_fulltext.xml')
        p=PACKAGE/'sources'/row['name'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),row['sha256'])
        import xml.etree.ElementTree as E
        root=E.parse(p).getroot();equation=next(x for x in root.iter('disp-formula') if x.attrib.get('id')=='eq2')
        self.assertIn('+',''.join(equation.itertext()))
    def test_preserved_previous_evidence(self):
        frozen=json.loads((PACKAGE/'PROTECTED_BASELINE.json').read_text())['files']
        self.assertEqual([p for p,v in frozen.items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=v],[])

if __name__=='__main__':unittest.main()
