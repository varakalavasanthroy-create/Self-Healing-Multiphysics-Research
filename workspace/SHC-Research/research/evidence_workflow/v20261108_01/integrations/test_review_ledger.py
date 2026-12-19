"""Controlled review identity, crash, tamper and non-approval checks.

Uses only fresh temporary SQLite/files, never a live n8n endpoint or decision.
"""
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_ledger as rl


class ReviewLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root=Path(self.temporary.name)
        self.database=self.root/'research.sqlite'
        self.case=str(uuid4())
        con=sqlite3.connect(self.database)
        try:
            con.execute('CREATE TABLE jobs(id TEXT PRIMARY KEY,state TEXT NOT NULL)')
            con.execute('INSERT INTO jobs VALUES(?,?)',(self.case,'COMPLETED'))
            con.commit()
        finally:con.close()
        self.artifact=self.root/'validation.json'
        self.artifact.write_text('{"scope":"CONTROLLED_SYNTHETIC_REVIEW_FIXTURE"}')
        self.ledger=rl.ReviewLedger(self.database,self.root)

    def queue(self):return self.ledger.queue(self.case,'VALIDATION','validation.json')

    @staticmethod
    def receipt(ident,digest):
        return {'http_status':202,'received':True,'valid':True,'schema_version':1,
                'review_id':ident,'artifact_sha256':digest,'decision':'PENDING_HUMAN_REVIEW',
                'approval_granted':False,'scheduler':'Prefect only'}

    def test_duplicate_identity_returns_one_review_after_reopen(self):
        a=self.queue(); b=rl.ReviewLedger(self.database,self.root).queue(self.case,'VALIDATION','validation.json')
        self.assertEqual(a['review_id'],b['review_id'])
        with self.ledger.db() as con:self.assertEqual(con.execute('SELECT COUNT(*) FROM scientific_reviews').fetchone()[0],1)

    def test_different_case_cannot_rebind_same_hash_and_stage(self):
        self.queue(); other=str(uuid4())
        with self.ledger.db() as con:con.execute('INSERT INTO jobs VALUES(?,?)',(other,'COMPLETED'))
        with self.assertRaises(ValueError):self.ledger.queue(other,'VALIDATION','validation.json')

    def test_unknown_authoritative_case_rejected(self):
        with self.assertRaises(ValueError):self.ledger.queue(str(uuid4()),'VALIDATION','validation.json')

    def test_sql_identity_mutation_is_rejected(self):
        row=self.queue()
        with self.assertRaises(sqlite3.IntegrityError):
            with self.ledger.db() as con:
                con.execute('UPDATE scientific_reviews SET artifact_path=? WHERE review_id=?',('other.json',row['review_id']))

    def test_tampered_artifact_never_sends(self):
        row=self.queue(); self.artifact.write_text('CHANGED FIXTURE')
        calls=[]
        with self.assertRaises(ValueError):
            self.ledger.deliver(row['review_id'],sender=lambda *args:calls.append(args))
        self.assertEqual(calls,[])
        self.assertEqual(self.ledger.get(row['review_id'])['status'],'INVALIDATED_ARTIFACT_CHANGED')

    def test_crash_after_claim_never_automatically_replays(self):
        row=self.queue(); calls=[]
        def crash(*args):
            calls.append(args)
            self.assertEqual(self.ledger.get(row['review_id'])['status'],'DELIVERING')
            raise KeyboardInterrupt('CONTROLLED CRASH AFTER DURABLE CLAIM')
        with self.assertRaises(KeyboardInterrupt):self.ledger.deliver(row['review_id'],sender=crash)
        other=rl.ReviewLedger(self.database,self.root)
        with self.assertRaises(RuntimeError):other.deliver(row['review_id'],sender=crash)
        self.assertEqual(len(calls),1)
        self.assertEqual(other.get(row['review_id'])['status'],'DELIVERING')

    def test_ambiguous_http_timeout_never_retries(self):
        row=self.queue(); calls=[]
        def timeout(*args):calls.append(args);raise TimeoutError('CONTROLLED HTTP OUTCOME UNKNOWN')
        with self.assertRaises(TimeoutError):self.ledger.deliver(row['review_id'],sender=timeout)
        with self.assertRaises(RuntimeError):self.ledger.deliver(row['review_id'],sender=timeout)
        self.assertEqual(len(calls),1)
        self.assertEqual(self.ledger.get(row['review_id'])['status'],'DELIVERY_UNCERTAIN')

    def test_wrong_receipt_is_not_delivery_or_approval(self):
        row=self.queue()
        def wrong(ident,digest):return self.receipt(str(uuid4()),digest)
        with self.assertRaises(ValueError):self.ledger.deliver(row['review_id'],sender=wrong)
        updated=self.ledger.get(row['review_id'])
        self.assertEqual(updated['status'],'DELIVERY_UNCERTAIN')
        self.assertIsNone(updated['receipt_json']);self.assertIsNone(updated['decision_json'])

    def test_verified_receipt_is_idempotent_and_still_pending_human(self):
        row=self.queue(); calls=[]
        def okay(*args):calls.append(args);return self.receipt(*args)
        delivered=self.ledger.deliver(row['review_id'],sender=okay)
        self.ledger.deliver(row['review_id'],sender=okay)
        self.assertEqual(len(calls),1)
        self.assertEqual(delivered['status'],'DELIVERED_PENDING_HUMAN')
        self.assertIsNone(delivered['decision_json'])

    def test_agent_cannot_record_approval(self):
        row=self.queue(); self.ledger.deliver(row['review_id'],sender=self.receipt)
        with self.assertRaises(ValueError):
            rl._record_local_decision(self.ledger,row['review_id'],'APPROVE','CONTROLLED AGENT',
                'Synthetic attempt must be rejected',row['artifact_sha256'],actor_type='agent',
                channel='interactive_local_cli',windows_user=rl.operator_windows_user())
        self.assertIsNone(self.ledger.get(row['review_id'])['decision_json'])

    def test_human_decision_still_rejects_changed_artifact(self):
        row=self.queue(); self.ledger.deliver(row['review_id'],sender=self.receipt)
        self.artifact.write_text('CONTROLLED TAMPER AFTER DELIVERY')
        with self.assertRaises(ValueError):
            rl._record_local_decision(self.ledger,row['review_id'],'APPROVE','CONTROLLED TEST REVIEWER',
                'Synthetic hash mismatch must be rejected',row['artifact_sha256'],actor_type='human',
                channel='interactive_local_cli',windows_user=rl.operator_windows_user())
        self.assertIsNone(self.ledger.get(row['review_id'])['decision_json'])

    def test_review_history_cannot_be_deleted(self):
        row=self.queue()
        with self.assertRaises(sqlite3.IntegrityError):
            with self.ledger.db() as con:con.execute('DELETE FROM scientific_reviews WHERE review_id=?',(row['review_id'],))


if __name__=='__main__':unittest.main()
