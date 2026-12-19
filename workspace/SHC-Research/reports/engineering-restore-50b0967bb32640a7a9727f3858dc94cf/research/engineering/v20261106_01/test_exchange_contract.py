import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
import uuid
from exchange_contract import validate

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        data=b'{"value":1}\n';(self.root/'case.json').write_bytes(data)
        self.m=dict(schema_version=1,case_id=str(uuid.uuid4()),stage='STRUCTURAL',classification='CONDITIONAL_ASSUMED',
            units=dict(length='m',stress='Pa',time='s',volume='m3',energy_release='J/m2'),
            coordinate_rotation=[[1,0,0],[0,1,0],[0,0,1]],time_s=[0],files=[dict(path='case.json',sha256=hashlib.sha256(data).hexdigest())],
            structural_verified=True,geometry_role='INTACT_CAPSULE_BENCHMARK',formulation_id=None,initial_supply_m3=1e-14,
            calibration_dataset_ids=[],validation_dataset_ids=[])
    def test_accepts_conditional_manifest_without_promoting_validation(self):
        self.assertEqual(validate(self.m,self.root)['physical_validation'],'NOT_INFERRED')
    def test_checksum_tampering(self):
        (self.root/'case.json').write_text('changed')
        with self.assertRaises(ValueError):validate(self.m,self.root)
    def test_path_escape(self):
        self.m['files'][0]['path']='../outside.json'
        with self.assertRaises(ValueError):validate(self.m,self.root)
    def test_wrong_units(self):
        self.m['units']['length']='mm'
        with self.assertRaises(ValueError):validate(self.m,self.root)
    def test_reflection_rejected(self):
        self.m['coordinate_rotation'][2][2]=-1
        with self.assertRaises(ValueError):validate(self.m,self.root)
    def test_no_benchmark_as_target_geometry(self):
        with self.assertRaises(ValueError):validate(self.m,self.root,require_target_cfd=True)
    def test_disjoint_holdout_required(self):
        self.m['calibration_dataset_ids']=['A'];self.m['validation_dataset_ids']=['A']
        with self.assertRaises(ValueError):validate(self.m,self.root)
    def test_duplicate_time_rejected(self):
        self.m['time_s']=[0,0]
        with self.assertRaises(ValueError):validate(self.m,self.root)
    def test_target_contract_only_syntax_not_physical_endorsement(self):
        self.m.update(geometry_role='CRACK_CAPSULE_RELEASE_GEOMETRY',formulation_id='TEST_METADATA_ONLY')
        self.assertEqual(validate(self.m,self.root,require_target_cfd=True)['status'],'MANIFEST_VERIFIED')
    def test_nan_rejected(self):
        self.m['coordinate_rotation'][0][0]=float('nan')
        with self.assertRaises(ValueError):validate(self.m,self.root)

if __name__=='__main__':unittest.main()
