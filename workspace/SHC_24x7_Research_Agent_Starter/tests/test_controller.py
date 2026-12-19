import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / 'shc_controller.py'
spec = importlib.util.spec_from_file_location('shc_controller', MODULE_PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_data = mod.DATA
        self.old_db = mod.DB
        self.old_token = mod.TOKEN_FILE
        mod.DATA = Path(self.tmp.name) / 'controller_data'
        mod.DB = mod.DATA / 'research_control.sqlite3'
        mod.TOKEN_FILE = mod.DATA / 'local_token.txt'
        self.workspace = Path(self.tmp.name) / 'research'
        self.workspace.mkdir()
        (self.workspace/'final.cas.h5').write_bytes(b'mock header: not real Fluent output')
        (self.workspace/'final.dat.h5').write_bytes(b'mock data: not real Fluent output')
        mod.initialize()
        self.cfg = {'project_root':str(self.workspace), 'stages':{}}

    def tearDown(self):
        mod.DATA = self.old_data
        mod.DB = self.old_db
        mod.TOKEN_FILE = self.old_token
        self.tmp.cleanup()

    def test_audit_preserves_existing_files_and_does_not_claim_validation(self):
        job = mod.create_job('audit', 'Inventory sample evidence files')
        before = (self.workspace/'final.dat.h5').read_bytes()
        with mod.connect() as c:
            record = dict(c.execute('SELECT * FROM jobs WHERE id=?',(job['id'],)).fetchone())
        mod.process_job(self.cfg, record)
        state = mod.fetch_job(job['id'])
        self.assertEqual('AUDIT_FINISHED_UNVERIFIED', state['status'])
        self.assertEqual((self.workspace/'final.dat.h5').read_bytes(), before)
        text = Path(state['report_path']).read_text(encoding='utf-8')
        self.assertIn('NOT PERFORMED', text)
        self.assertIn('`.cas.h5`: 1', text)

    def test_identical_job_is_deduplicated(self):
        first = mod.create_job('audit','Look at saved cases')
        second = mod.create_job('audit','Look at saved cases')
        self.assertEqual(first['id'], second['id'])
        self.assertTrue(second['existing'])

    def test_unconfigured_research_blocks(self):
        job = mod.create_job('research','Review selected local papers')
        with mod.connect() as c:
            record = dict(c.execute('SELECT * FROM jobs WHERE id=?',(job['id'],)).fetchone())
        mod.process_job(self.cfg, record)
        with mod.connect() as c:
            record = dict(c.execute('SELECT * FROM jobs WHERE id=?',(job['id'],)).fetchone())
        mod.process_job(self.cfg, record)
        state = mod.fetch_job(job['id'])
        self.assertEqual('BLOCKED_UNCONFIGURED', state['status'])
        self.assertEqual(1, state['stage'])

    def test_approval_required_for_matlab(self):
        job = mod.create_job('research','Run an approved MATLAB benchmark')
        with mod.connect() as c:
            c.execute('UPDATE jobs SET stage=3 WHERE id=?',(job['id'],))
            record = dict(c.execute('SELECT * FROM jobs WHERE id=?',(job['id'],)).fetchone())
        # Configured executable is fake, but must not run BEFORE approval.
        cfg = {'project_root': str(self.workspace), 'stages': {'matlab': {
            'mode':'command', 'command':[str(self.workspace/'nonexistent.exe')]}}}
        mod.process_job(cfg, record)
        self.assertEqual('WAITING_APPROVAL', mod.fetch_job(job['id'])['status'])
        approval = mod.approve(job['id'],'matlab','reject')
        self.assertEqual('BLOCKED_REJECTED',approval['status'])

    def test_interrupted_running_job_requires_review(self):
        job = mod.create_job('research','Verify unexpected restart status')
        with mod.connect() as c:
            c.execute("UPDATE jobs SET status='RUNNING' WHERE id=?",(job['id'],))
        mod.initialize()
        self.assertEqual('RECOVERY_REVIEW',mod.fetch_job(job['id'])['status'])

if __name__=='__main__': unittest.main()
