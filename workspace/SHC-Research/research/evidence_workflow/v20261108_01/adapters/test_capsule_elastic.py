"""Controlled guard/generator tests; no solver, licence or real DPF launch."""
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
import capsule_elastic as adapter


class CapsuleAdapterTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory(prefix='SHC-Evidence-Adapter-Test-')
        self.root = Path(self.scratch.name).resolve()
        self.assertEqual(self.root.parent, Path(tempfile.gettempdir()).resolve())

    def tearDown(self):
        self.scratch.cleanup()

    def test_reviewed_meshes_refine_and_never_replace_output(self):
        counts = []
        for level in range(3):
            folder = self.root / str(level)
            state = adapter.prepare_mesh(folder, level)
            self.assertEqual(state['status'], 'PREPARED_NOT_SOLVED')
            manifest = json.loads((folder / 'manifest.json').read_text())
            counts.append((len(manifest['nodes']), len(manifest['elements'])))
            self.assertEqual(manifest['domain_factor'], 40)
            self.assertNotIn('/EXIT', (folder / 'capsule.inp').read_text())
            nodes={int(n):xy for n,xy in manifest['nodes'].items()}
            geometry=state['configuration'];a=geometry['inner_radius_m'];b=geometry['outer_radius_m']
            self.assertTrue(all(math.hypot(*xy)>=a*(1-1e-12) for xy in nodes.values()))
            for element in manifest['elements']:
                corners=[nodes[n] for n in element['nodes'][:4]]
                area=sum(x*v-u*y for (x,y),(u,v) in zip(corners,corners[1:]+corners[:1]))/2
                self.assertGreater(area,0)
                if element['material']==2:
                    self.assertTrue(all(a*(1-1e-12)<=math.hypot(*nodes[n])<=b*(1+1e-12) for n in element['nodes']))
            with self.assertRaises(FileExistsError):adapter.prepare_mesh(folder, level)
        for previous, current in zip(counts, counts[1:]):
            self.assertLess(previous[0], current[0]);self.assertLess(previous[1], current[1])

    def test_unreviewed_meshes_rejected_before_writing(self):
        for level in [True, False, -1, 3, 0.0, 0.5, '0', None]:
            with self.assertRaises(ValueError):adapter.prepare_mesh(self.root / 'bad', level)
        self.assertFalse((self.root / 'bad').exists())

    def test_nonfinite_and_empty_solver_exports_fail_closed(self):
        path = self.root / 'synthetic.csv'
        for contents in ['value\n', 'value\nnan\n', 'value\ninf\n']:
            path.write_text(contents)
            with self.assertRaises(ValueError):adapter._finite_csv(path)

    def test_missing_actual_rst_never_starts_dpf(self):
        from ansys.dpf import core as dpf
        with patch.object(dpf, 'start_local_server') as start:
            with self.assertRaisesRegex(RuntimeError, 'Missing actual solver RST'):
                adapter.extract_dpf(self.root)
            start.assert_not_called()

    def test_resource_reserves_and_existing_solver_fail_before_launch(self):
        import psutil
        good=Mock(available=9*1024**3);disk=Mock(free=21*1024**3)
        with patch.object(psutil,'virtual_memory',return_value=good), \
             patch.object(psutil,'cpu_count',return_value=2), \
             patch.object(adapter.shutil,'disk_usage',return_value=disk), \
             patch.object(psutil,'process_iter',return_value=[]):
            adapter.resource_preflight()
            with patch.object(psutil,'cpu_count',return_value=1):
                with self.assertRaisesRegex(RuntimeError,'Two CPU'):adapter.resource_preflight()
            with patch.object(psutil,'virtual_memory',return_value=Mock(available=1024)):
                with self.assertRaisesRegex(RuntimeError,'RAM'):adapter.resource_preflight()
            with patch.object(adapter.shutil,'disk_usage',return_value=Mock(free=1024)):
                with self.assertRaisesRegex(RuntimeError,'disk'):adapter.resource_preflight()
            running=Mock(info={'pid':123,'name':'ANSYS261.exe'})
            with patch.object(psutil,'process_iter',return_value=[running]):
                with self.assertRaisesRegex(RuntimeError,'Existing ANSYS'):adapter.resource_preflight()

    def test_empty_dpf_fields_cannot_pass_extraction(self):
        from ansys.dpf import core as dpf
        (self.root / 'capsule.rst').write_bytes(b'SYNTHETIC_NOT_A_RESULT_FILE')
        server = Mock();model = Mock();model.results.displacement.return_value.eval.return_value = []
        with patch.object(dpf, 'start_local_server', return_value=server), \
             patch.object(dpf, 'Model', return_value=model):
            with self.assertRaisesRegex(RuntimeError, 'no displacement fields'):
                adapter.extract_dpf(self.root)
        server.shutdown.assert_called_once()
        self.assertFalse((self.root / 'dpf_extraction.json').exists())


if __name__ == '__main__':unittest.main()
