import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import uuid
from shc.architecture_state import Registry,sha,local_database,file_sha,ROOT


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.reg=Registry(Path(self.tmp.name)/'registry.sqlite')

    def test_same_inputs_and_request_do_not_duplicate_job(self):
        a=str(uuid.uuid4());b=str(uuid.uuid4());inputs={'operation':'controlled-test','unit':'m'}
        self.assertIsNone(self.reg.reserve(a,inputs,'prefect-fixture'))
        self.assertEqual(self.reg.reserve(b,inputs,'new-prefect-fixture')['id'],a)
        with self.assertRaises(ValueError):self.reg.reserve(a,{'operation':'changed'},'other')

    def test_laptop_offline_before_start_selects_desktop_once(self):
        with self.assertRaises(PermissionError):self.reg.claim('job','laptop',laptop_online=False)
        self.assertEqual(self.reg.claim('job','desktop')['owner'],'desktop')
        with self.assertRaises(RuntimeError):self.reg.claim('job','desktop')

    def test_disconnected_running_laptop_is_unknown_not_rerun(self):
        self.reg.claim('job','laptop',laptop_online=True)
        self.reg.transition_claim('job','laptop',1,'RUNNING');self.reg.transition_claim('job','laptop',1,'OUTCOME_UNKNOWN')
        with self.assertRaises(RuntimeError):self.reg.claim('job','desktop',laptop_online=False)
        with self.assertRaises(PermissionError):self.reg.transition_claim('job','desktop',1,'COMPLETED')
        with self.assertRaises(PermissionError):self.reg.transition_claim('job','laptop',2,'COMPLETED')

    def test_ansys_cannot_be_assigned_to_laptop(self):
        with self.assertRaises(PermissionError):self.reg.claim('solver','laptop',True,'ANSYS')

    def test_approval_is_hash_bound_and_immutable(self):
        graph=str(uuid.uuid4());h=sha({'case':'fixture'});ident=self.reg.decision(graph,h,'REJECT','CONTROLLED_TEST_OPERATOR','Controlled rejection test')
        self.assertEqual(self.reg.get_decision(ident,graph,h)['decision'],'REJECT')
        with self.assertRaises(PermissionError):self.reg.get_decision(ident,graph,sha({'case':'other'}))
        with self.reg.db() as d:
            with self.assertRaises(sqlite3.IntegrityError):d.execute('DELETE FROM decisions')

    def test_network_wal_paths_and_invalid_status_rejected(self):
        for p in ['//unapproved-server/share/a.sqlite','\\\\unapproved-server\\share\\a.sqlite']:
            with self.assertRaises(ValueError):local_database(p)
        with self.assertRaises(ValueError):self.reg.event('case','stage','COMPLETE',{})


if __name__=='__main__':unittest.main()
