"""Current package acceptance tests; no new material data are created."""
import csv
import hashlib
import json
from pathlib import Path
import unittest

PACKAGE=Path(__file__).resolve().parent
ROOT=PACKAGE.parents[2]


class Phase11PackageTests(unittest.TestCase):
    def test_frozen_baseline_preserved(self):
        files=json.loads((PACKAGE/'BASELINE_MANIFEST.json').read_text())['files']
        self.assertEqual(len(files),1418)
        for relative,digest in files.items():
            self.assertEqual(hashlib.sha256((ROOT/relative).read_bytes()).hexdigest(),digest,relative)

    def test_parameter_evidence_not_promoted(self):
        with (PACKAGE/'PARAMETER_IDENTIFICATION_MATRIX.csv').open(encoding='utf-8-sig') as stream:
            rows=list(csv.DictReader(stream))
        self.assertEqual(len(rows),73)
        self.assertEqual(len({r['parameter'] for r in rows}),len(rows))
        self.assertEqual({r['critical_unknown'] for r in rows},set('ABCDE'))
        for row in rows:
            self.assertIn(row['status'],{'PUBLISHED','ASSUMED','SYNTHETIC','MEASURED','OPEN'})
            self.assertNotEqual(row['status'],'MEASURED')
            self.assertEqual(row['published_transfer_approved'],'false')
            for key in ('SI_unit','measurement_method','instrument','measurement_uncertainty','validation_requirement',
                        'source','source_page_figure','execution_id','software_version','input_configuration'):
                self.assertTrue(row[key],(row['parameter'],key))
        mapping={r['parameter']:r for r in rows}
        self.assertEqual(float(mapping['halfCrack']['existing_provisional_value']),.1)
        self.assertEqual(mapping['theta']['SI_unit'],'rad')
        self.assertAlmostEqual(float(mapping['theta']['existing_provisional_value']),25*3.141592653589793/180)
        self.assertEqual(mapping['V0']['target_parameter_status'],'DECLARED_NORMALIZATION_NOT_INDEPENDENTLY_FITTED')

    def test_estimator_source_is_byte_preserved(self):
        source=ROOT/'imports/analytical-9e20085dd0f6/engineering_enhancement/phase11_calibration/versions/v20261106_01'
        for name in ('WEIBULL_PARAMETER_ESTIMATION.m','testPhase11Weibull.m','exportSyntheticFitFixture.m'):
            self.assertEqual((source/name).read_bytes(),(PACKAGE/name).read_bytes())

    def test_actual_execution_and_independent_checks(self):
        output=max((PACKAGE/'executions').glob('exec_*'),key=lambda p:p.stat().st_mtime)
        run=json.loads((output/'execution.json').read_text())
        self.assertEqual(run['status'],'SOFTWARE_CHECKS_PASSED_PREPARATION_ONLY')
        self.assertEqual(run['inference']['passed'],6)
        self.assertEqual(run['planning']['passed'],3)
        self.assertEqual(run['phase12Entry'],'NOT_MET')
        self.assertEqual(run['scientificValidation'],'NOT_ESTABLISHED')
        self.assertEqual(json.loads((output/'independent_phase11_checks.json').read_text())['count'],23)
        self.assertEqual(json.loads((output/'sample_planning.json').read_text())['selectedCapsuleCount'],[])

    def test_formal_baseline_counts_not_replaced_by_desktop_grid(self):
        data=json.loads((PACKAGE/'FORMAL_BASELINE_RECONCILIATION.json').read_text())
        self.assertEqual(data['framework']['passed'],53)
        self.assertEqual(data['independent']['passed'],16)
        self.assertEqual(data['independent_assertions'],1350)
        self.assertEqual(data['optimization']['paretoCount'],5)
        self.assertEqual(data['amendment']['halfCrack_m'],.1)

    def test_required_reports_and_no_fabricated_acquisition(self):
        for name in ('PROJECT_INSPECTION.md','EXPERIMENTAL_PARAMETER_IDENTIFICATION.md','CALIBRATION_PRIORITY_MATRIX.csv',
                     'SHELL_CHARACTERIZATION_PROTOCOL.md','WEIBULL_CALIBRATION_PROTOCOL.md','WEIBULL_FIT_REPORT.md',
                     'CAPSULE_COUNT_PLANNING.md','CRACK_PROPAGATION_ACTIVATION_PROTOCOL.md','FAILURE_MODE_CLASSIFICATION.csv',
                     'EXPERIMENTAL_MEASUREMENT_ROADMAP.md','PHASE11_SCIENTIFIC_AUDIT.md','PROJECT_ROADMAP.md',
                     'PHASE12_ENTRY_CRITERIA.md','REPRODUCIBILITY_GUIDE.md','SOURCE_REVIEW.csv'):
            self.assertTrue((PACKAGE/name).is_file(),name)
        with (PACKAGE/'OBSERVATIONS_TEMPLATE.csv').open(encoding='utf-8-sig') as stream:
            self.assertEqual(list(csv.DictReader(stream)),[])
        pilot=json.loads((PACKAGE/'PILOT_DESIGN.template.json').read_text())
        self.assertIsNone(pilot['capsule_counts_per_batch'])
        self.assertIsNone(pilot['effect_size'])
        self.assertEqual(pilot['status'],'PILOT_REQUIRED_NO_TARGET_COUNT_SELECTED')


if __name__=='__main__':unittest.main(verbosity=2)
