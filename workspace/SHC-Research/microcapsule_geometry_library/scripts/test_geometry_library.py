"""Executed analytical and artifact regression tests, not physical validation."""
import json, math, unittest, hashlib, sys
from pathlib import Path
import numpy as np
from generate_microcapsule_geometries import BASE, defaults, paths, validate_config
sys.path.insert(0,str(BASE.parent))
from shc.core import CapsuleGeometry

class GeometryTests(unittest.TestCase):
    def test_correct_rve_formula_and_units(self):
        d=180e-6;vf=.1;side=d*(math.pi/(6*vf))**(1/3)
        self.assertAlmostEqual(side*1e6,312.56382472068267,places=8)
        self.assertAlmostEqual(math.pi*d**3/(6*side**3),vf,places=14)
        self.assertAlmostEqual((side*1000)**3*1e-9,side**3,places=24)
        wrong=d*(4*math.pi/(3*vf))**(1/3)
        self.assertAlmostEqual(wrong/side,2)
        self.assertIn('SI_UNIT(.MILLI.,.METRE.)',(BASE/'cad/v6/G01/G01_Mechanical.step').read_text())

    def test_core_shell_independent_analytical_check(self):
        d=.180;t=.0018;side=d*(math.pi/.6)**(1/3)
        existing=CapsuleGeometry(matrix_mm=(side,side,side),diameter_mm=d,shell_mm=t).volumes()
        outer=math.pi*d**3/6;core=math.pi*(d-2*t)**3/6
        self.assertAlmostEqual(existing['core_mm3'],core,places=15)
        self.assertAlmostEqual(existing['shell_mm3'],outer-core,places=15)
        self.assertAlmostEqual(core/outer,(1-2*t/d)**3,places=14)
        self.assertAlmostEqual(sum(existing.values()),side**3,places=14)

    def test_invalid_inputs_and_paths_rejected(self):
        cfg=defaults()[0]
        for change in [{'thickness_um':0},{'thickness_um':90},{'thickness_um':91},{'diameter_um':-1},{'diameter_um':float('nan')},{'volume_fraction':1},{'aperture_um':0},{'id':'../../escape'},{'shapes':['unknown']},{'shapes':['sphere']*2},{'orientations_deg':[[0,0]]},{'path_override_fraction':[[-.5,0],[-.5,.1],[.5,0]]}]:
            with self.subTest(change=change),self.assertRaises(ValueError):validate_config({**cfg,**change})

    def test_default_configs_valid_and_shape_modes_separate(self):
        for cfg in defaults():validate_config(cfg)
        self.assertEqual(defaults()[6]['mode'],'III')
        self.assertEqual(defaults()[6]['crack'],'curved')
        self.assertEqual(len(defaults()[10]['shapes']),3)

    def test_seeded_path_reproducibility_continuity_and_real_zigzag(self):
        a=paths('random',.31256,.09,42)[0]
        self.assertEqual(a,paths('random',.31256,.09,42)[0])
        self.assertNotEqual(a,paths('random',.31256,.09,43)[0])
        for kind in ['straight','zigzag','curved','random','branched','network']:
            p=np.asarray(paths(kind,.31256,.09,42)[0]);self.assertTrue(np.all(np.diff(p[:,0])>0));self.assertTrue(np.all(np.linalg.norm(np.diff(p,axis=0),axis=1)>0))
        z=np.asarray(paths('zigzag',.31256,.09,42)[0]);self.assertGreater(z[:,1].max(),0);self.assertLess(z[:,1].min(),0)

    def test_all_12_distinct_native_cad_and_reimport_evidence(self):
        hashes=[]
        for i in range(1,13):
            cid=f'G{i:02d}';root=BASE/'cad/v6'/cid
            d=json.loads((root/'validation.json').read_text());a=json.loads((BASE/'validation'/f'{cid}_independent.json').read_text())
            hashes.append(hashlib.sha256((root/f'{cid}_Mechanical.brep').read_bytes()).hexdigest())
            self.assertTrue(a['BREP']['Mechanical']['passed']);self.assertTrue(a['BREP']['Fluent']['passed'])
            self.assertEqual(d['fluid_connected_components'],1)
            self.assertAlmostEqual(d['outer_inclusion_volume_mm3']/d['cell_side_mm']**3,.1,places=12)
            self.assertTrue(all(v>0 for v in d['region_volumes_mm3'].values()))
            self.assertFalse(d['simulated_fracture_or_flow'])
            if i==1:
                expected=CapsuleGeometry(matrix_mm=(d['cell_side_mm'],)*3,diameter_mm=.18,shell_mm=.0018).volumes()
                self.assertAlmostEqual(d['region_volumes_mm3']['CAPSULE_CORE'],expected['core_mm3'],places=12)
        self.assertEqual(len(set(hashes)),12)

    def test_step_failures_are_explicitly_preserved(self):
        failed=[]
        for i in range(1,13):
            cid=f'G{i:02d}';d=json.loads((BASE/'cad/v6'/cid/'validation.json').read_text())
            if not d['mechanical_step']['step_reimport_pass']:failed.append(cid)
        self.assertEqual(failed,['G05','G06','G07','G10','G11'])

    def test_replacement_volume_meshes_are_nonempty_positive_and_unqualified(self):
        for i in range(1,13):
            cid=f'G{i:02d}';a=json.loads((BASE/'validation'/f'{cid}_independent.json').read_text())
            self.assertEqual(len(a['mesh_levels']),3)
            for m in a['mesh_levels']:
                self.assertGreater(m['elements'],0);self.assertGreater(m['minSICN'],0)
                self.assertIn('UNQUALIFIED',m['status'])
                self.assertGreater((BASE/'meshes'/cid/f"{cid}_Fluent_{m['level']}.msh").stat().st_size,1000)

    def test_boundary_metadata_and_loading_bases(self):
        for i in range(1,13):
            cid=f'G{i:02d}'
            f=json.loads((BASE/'fluent'/cid/'boundary_candidates.json').read_text())
            self.assertTrue(f['all_boundary_faces_covered']);self.assertTrue(f['gas_ports_detected'])
            self.assertGreater(f['initial_liquid_volume_mm3'],0);self.assertGreater(f['initial_gas_volume_mm3'],0)
            b=json.loads((BASE/'mechanical'/cid/'loading_frames_reviewed.json').read_text())
            a=np.array([b['local_basis'][k] for k in ['tangent','normal','front']])
            np.testing.assert_allclose(a@a.T,np.eye(3),atol=1e-12)
            self.assertFalse(b['pure_mode_verified'])

    def test_previews_and_configurations_exist(self):
        self.assertEqual(len(json.loads((BASE/'configurations/all_cases.json').read_text())),12)
        for i in range(1,13):
            cid=f'G{i:02d}'
            for view in ['isometric','front','side','top','section','transparent','crack_only','cutaway','path_network']:
                self.assertGreater((BASE/'previews'/cid/f'{view}.png').stat().st_size,1000)
            self.assertGreater((BASE/'previews'/cid/'interactive.html').stat().st_size,1000)

    def test_closed_boundary_meshes_and_paired_fluid_no_overlap(self):
        for i in range(1,13):
            d=json.loads((BASE/'validation'/f'G{i:02d}_topology.json').read_text())
            self.assertTrue(all(x['closed_boundary_mesh'] for x in d['closure'].values()))
        p=json.loads((BASE/'fluent/G12/paired_assembly_validation.json').read_text())
        self.assertTrue(p['STEP_total_volume_reimport_pass'])
        self.assertLess(p['volume_partition_relative_error'],1e-8)
        self.assertTrue(all(v<1e-13 for v in p['solid_fluid_overlap_mm3'].values()))
        self.assertFalse(p['structural_handoff_verified'])

    def test_region_nonoverlap_and_capsule_clearance(self):
        data=json.loads((BASE/'validation/region_clearance.json').read_text())
        self.assertEqual(len(data),12)
        for row in data:
            self.assertEqual(row['status'],'EXECUTED');self.assertTrue(row['no_region_volume_overlap'])
            self.assertGreater(row['capsule_bbox_min_matrix_clearance_mm'],0)
            if row['capsule_min_clearance_mm'] is not None:self.assertGreater(row['capsule_min_clearance_mm'],0)
            self.assertTrue(row['main_path_continuous_polyline']);self.assertTrue(row['main_path_strictly_increasing_x'])

    def test_solid_volume_meshes_if_present(self):
        records=list((BASE/'validation').glob('G??_solid_mesh.json'))
        self.assertEqual(len(records),12,'Wait for all 12 actual mesh records before final acceptance')
        for path in records:
            data=json.loads(path.read_text());self.assertEqual(len(data),3)
            for row in data:
                self.assertEqual(row['status'],'EXECUTED_PRELIMINARY')
                self.assertGreater(row['tetrahedra'],0);self.assertGreater(row['minSICN'],0)
                self.assertEqual(set(row['region_map']),{'MATRIX_EPOXY','CAPSULE_SHELL','CAPSULE_CORE'})
                self.assertIn('NOT_',row['qualification'])

    def test_mechanical_inp_independent_connectivity_and_regions(self):
        rows=json.loads((BASE/'validation/mechanical_inp_roundtrip.json').read_text())
        self.assertEqual(len(rows),12)
        for row in rows:
            self.assertTrue(row['independent_text_parse_connectivity_pass'])
            self.assertEqual(row['tetrahedra_before'],sum(row['material_region_ELSETs'].values()))
            self.assertLess(row['max_node_coordinate_error_mm'],1e-12)
            self.assertEqual(row['actual_ANSYS_import'],'UNTESTED')

if __name__=='__main__':unittest.main(verbosity=2)
