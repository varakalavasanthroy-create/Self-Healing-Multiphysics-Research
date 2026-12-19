"""Adversarial provenance, interpretation and duplicate-execution boundaries."""
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from uuid import uuid4
from pydantic import ValidationError
from shc.evidence import EvidenceStore, Paper, Fact, Evaluation, Handoff, digest, stage_gate


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.text=self.root/'published.txt'
        self.text.write_text('Methods section. Mean capsule diameter was 155 micrometres. Different shell and core.','utf-8')
        self.db=EvidenceStore(self.root/'research.sqlite',self.root)
        self.paper=Paper(paper_id='FIXTURE_PAPER',doi='10.1234/controlled-fixture',title='Synthetic contract fixture only',authors=['Test Author'],
            year=2026,publication='Contract test',source_url='https://example.invalid/paper',full_text_path='published.txt',
            sha256=digest(self.text),authorized_access='AUTHORIZED_LOCAL_COPY',full_text_format='TEXT',
            metadata_verified_url='https://example.invalid/metadata',material_system='Synthetic different system',
            target_applicability='DIFFERENT_SYSTEM',limitations='Not a real publication or experimental datum')
        self.fact=Fact(fact_id='FIXTURE_FACT',paper_id='FIXTURE_PAPER',property_name='mean capsule diameter',value=155e-6,unit='m',
            evidence_type='MEASURED',composition='Synthetic shell/core fixture',conditions='Contract validation only',
            uncertainty='Unknown sample size',confidence='LOW',location={'section':'Methods','page':'1','quote':'Mean capsule diameter was 155 micrometres.'})

    def seed(self):self.db.add_paper(self.paper);self.db.add_fact(self.fact)

    def test_retrieval_returns_original_evidence_and_no_target_promotion(self):
        self.seed();result=self.db.retrieve('capsule diameter')[0]
        self.assertEqual(result['fact']['location']['quote'],self.fact.location.quote)
        self.assertTrue(result['source_integrity_verified'])
        self.assertEqual(result['fact']['target_transfer'],'NOT_APPROVED')

    def test_fabricated_quote_rejected(self):
        self.db.add_paper(self.paper)
        with self.assertRaisesRegex(ValueError,'quote not found'):
            self.db.add_fact(self.fact.model_copy(update={'location':self.fact.location.model_copy(update={'quote':'Unsupported invented observation'})}))

    def test_tampered_full_text_cannot_enter_database(self):
        self.text.write_text('Replaced evidence')
        with self.assertRaisesRegex(ValueError,'checksum mismatch'):self.db.add_paper(self.paper)

    def test_retrieval_exposes_later_tamper(self):
        self.seed();self.text.write_text('Changed original evidence')
        self.assertFalse(self.db.retrieve('capsule')[0]['source_integrity_verified'])

    def test_external_file_rejected(self):
        with self.assertRaisesRegex(ValueError,'project-contained'):
            self.db.add_paper(self.paper.model_copy(update={'full_text_path':'../unapproved.txt'}))

    def test_append_only_records_and_changed_identity(self):
        self.seed()
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db.connect() as db:db.execute('DELETE FROM facts')
        with self.assertRaisesRegex(ValueError,'identity changed'):
            self.db.add_fact(self.fact.model_copy(update={'value':2e-4}))

    def test_unknown_value_invalid_unit_and_missing_locator_rejected(self):
        raw=self.fact.model_dump()
        for update in [{'evidence_type':'UNKNOWN'},{'unit':'MPa'},{'location':{'section':'Methods','quote':'Some claimed phrase'}}]:
            with self.assertRaises(ValidationError):Fact.model_validate({**raw,**update})

    def test_search_deduplication_and_budget(self):
        self.assertTrue(self.db.reserve_search('Capsule rupture','openalex',1))
        self.assertFalse(self.db.reserve_search(' capsule   RUPTURE ','openalex',1))
        with self.assertRaisesRegex(RuntimeError,'budget exhausted'):self.db.reserve_search('Different query','openalex',1)

    def test_duplicate_running_job_and_changed_inputs_refused(self):
        request,run=str(uuid4()),str(uuid4());inputs={'source':'frozen'}
        self.assertIsNone(self.db.reserve_job(request,inputs,run))
        with self.assertRaisesRegex(RuntimeError,'reconciliation'):self.db.reserve_job(str(uuid4()),inputs,str(uuid4()))
        with self.assertRaisesRegex(ValueError,'changed inputs'):self.db.reserve_job(request,{'source':'changed'},run)

    def test_cached_completion_requires_intact_artifacts(self):
        request=str(uuid4());inputs={'source':'frozen'}
        self.db.reserve_job(request,inputs,str(uuid4()))
        result={'artifacts':{'published.txt':digest(self.text)}}
        self.db.finish_job(request,'COMPLETED',result)
        self.assertEqual(self.db.reserve_job(str(uuid4()),inputs,str(uuid4())),result)
        self.text.write_text('corrupted')
        with self.assertRaisesRegex(RuntimeError,'checksum mismatch'):self.db.reserve_job(str(uuid4()),inputs,str(uuid4()))

    def test_crash_restart_does_not_replay(self):
        request=str(uuid4());inputs={'case':'owned'}
        self.db.reserve_job(request,inputs,str(uuid4()))
        reopened=EvidenceStore(self.db.path,self.root)
        with self.assertRaisesRegex(RuntimeError,'reconciliation'):reopened.reserve_job(request,inputs,str(uuid4()))

    def test_conflicting_request_and_completed_digest_cannot_hide_identity_reuse(self):
        first,second=str(uuid4()),str(uuid4())
        self.db.reserve_job(first,{'case':'first'},str(uuid4()))
        self.db.finish_job(first,'COMPLETED',{'artifacts':{'published.txt':digest(self.text)}})
        self.db.reserve_job(second,{'case':'second'},str(uuid4()))
        with self.assertRaisesRegex(ValueError,'changed inputs'):
            self.db.reserve_job(second,{'case':'first'},str(uuid4()))

    def test_pdf_text_derivative_tamper_is_visible_in_retrieval(self):
        binary=self.root/'original.pdf';binary.write_bytes(b'Controlled test artifact, not a PDF')
        paper=self.paper.model_copy(update={'full_text_path':'original.pdf','sha256':digest(binary),
            'full_text_format':'PDF_WITH_TEXT','extracted_text_path':'published.txt','extracted_text_sha256':digest(self.text)})
        self.db.add_paper(paper);self.db.add_fact(self.fact)
        self.text.write_text('Changed derivative')
        self.assertFalse(self.db.retrieve('capsule')[0]['source_integrity_verified'])

    def test_analytical_agreement_does_not_unlock_fracture_cfd_or_optimization(self):
        for stage in ['FRACTURE','CFD','OPTIMIZATION']:
            self.assertFalse(stage_gate(stage,{'structural_numerically_verified':True})['allowed'])
        self.assertFalse(stage_gate('MATLAB',{'papers_verified':'true','source_fact_verified':True,'physics_specification':True})['allowed'])

    def test_no_physical_validation_without_independent_experiment(self):
        with self.assertRaises(ValidationError):
            Evaluation(case_id=str(uuid4()),model_version='fixture',evidence_ids=['FIXTURE_FACT'],assumptions=['linear elastic'],
                metrics={'error':.001},metric_units={'error':'1'},classification='PHYSICALLY VALIDATED')

    def test_role_cannot_escalate_or_execute(self):
        raw={'request_id':str(uuid4()),'stage':'DISCOVERY','sender_role':'discovery','evidence_ids':[],
             'parent_case_ids':[],'input_sha256':'a'*64,'action':'PROPOSE'}
        Handoff.model_validate(raw)
        for change in [{'action':'EXECUTE'},{'stage':'STRUCTURAL'},{'delegation_depth':2},{'confidential':False}]:
            with self.assertRaises(ValidationError):Handoff.model_validate({**raw,**change})


if __name__=='__main__':unittest.main()
