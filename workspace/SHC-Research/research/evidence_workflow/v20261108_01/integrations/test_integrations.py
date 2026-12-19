"""Controlled contract checks; no LLM, notification, solver or library write."""
import json
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hermes_coordinator as hc
from zotero_export import to_ris
import configure_n8n_review as review


class ScientificIntegrationTests(unittest.TestCase):
    def payload(self):
        return {'problem': 'PMMA/DCPD/epoxy elastic comparison', 'evidence': [{
            'evidence_id': 'E1', 'paper_id': 'P1', 'source_location': 'p. 2 Eq. 1',
            'fact': 'SOURCE DATA ONLY'}], 'delegation_depth': 0}

    def proposal(self):
        return {'role': 'discovery', 'decision': 'REQUIRES_REVIEW',
                'evidence_ids': ['E1'], 'gaps': ['Unknown target composition'],
                'proposed_next_role': 'paper_analysis'}

    def test_fixed_dag_dry_run_has_no_execution_rights(self):
        result = hc.coordinate(self.payload())
        self.assertEqual([r['role'] for r in result['roles']], list(hc.ROLE_ORDER))
        self.assertTrue(all(r['execution_rights'] == [] for r in result['roles']))
        self.assertTrue(all(r['status'] == 'DRY_RUN_NOT_INFERRED' for r in result['roles']))

    def test_nested_delegation_rejected(self):
        p = self.payload(); p['delegation_depth'] = 1
        with self.assertRaises(ValueError): hc.coordinate(p)

    def test_role_cannot_self_approve(self):
        p = self.proposal(); p['decision'] = 'APPROVED'
        with self.assertRaises(ValueError): hc.validate_proposal(p, 'discovery', {'E1'})

    def test_unavailable_evidence_reference_rejected(self):
        p = self.proposal(); p['evidence_ids'] = ['INVENTED']
        with self.assertRaises(ValueError): hc.validate_proposal(p, 'discovery', {'E1'})

    def test_delegation_loop_rejected(self):
        p = self.proposal(); p['proposed_next_role'] = 'discovery'
        with self.assertRaises(ValueError): hc.validate_proposal(p, 'discovery', {'E1'})

    def test_valid_proposal_is_still_only_review(self):
        self.assertEqual(hc.validate_proposal(self.proposal(), 'discovery', {'E1'})['decision'], 'REQUIRES_REVIEW')

    def test_ris_round_trip_fields(self):
        text = to_ris([{'paper_id': 'P1', 'doi': '10.1234/example', 'title': 'Controlled fixture',
                       'authors': ['Researcher, A'], 'year': 2026, 'journal': 'Synthetic test'}])
        fields = {}
        for line in text.splitlines():
            if line.strip(): fields.setdefault(line[:2], []).append(line[6:])
        self.assertEqual(fields['DO'], ['10.1234/example'])
        self.assertEqual(fields['AU'], ['Researcher, A'])
        self.assertEqual(fields['TY'], ['JOUR'])
        self.assertEqual(fields['ER'], [''])

    def test_ris_field_injection_rejected(self):
        with self.assertRaises(ValueError):
            to_ris([{'doi': '10.1234/example', 'title': 'Unsafe\nER  -', 'authors': ['A'], 'year': 2026}])

    def test_ris_duplicate_doi_rejected(self):
        row = {'doi': '10.1234/example', 'title': 'Fixture', 'authors': ['A'], 'year': 2026}
        with self.assertRaises(ValueError): to_ris([row, row])

    def test_n8n_candidate_cannot_schedule_or_send(self):
        w = json.loads((Path(__file__).parent/'n8n-review.workflow.json').read_text())
        self.assertFalse(w['active'])
        webhook = next(n for n in w['nodes'] if n['id'] == 'incoming')
        self.assertEqual(webhook['parameters']['authentication'], 'headerAuth')
        allowed = {'n8n-nodes-base.webhook', 'n8n-nodes-base.respondToWebhook', 'n8n-nodes-base.code'}
        self.assertTrue(all(n['type'] in allowed for n in w['nodes']))
        validator = next(n for n in w['nodes'] if n['id']=='validate')['parameters']['jsCode']
        self.assertNotIn('eval(',validator)
        self.assertNotIn('require(',validator)
        self.assertIn('approval_granted:false',validator)

    def test_router_guard_rejects_cloud_or_additional_targets(self):
        class Client:
            def __init__(self, cloud, targets): self.cloud, self.targets = cloud, targets
            def open(self, request, timeout):
                route = request.full_url.rsplit('/api/', 1)[1]
                data = {
                    'auth/login': {}, 'settings': {'cloudEnabled': self.cloud},
                    'combos': {'combos': [{'name': 'shc-hermes', 'models': self.targets, 'config': {'maxRetries': 0}}]},
                    'provider-nodes': {'nodes': [{'prefix': 'shc-local', 'baseUrl': 'http://127.0.0.1:11434/v1'}]},
                }[route]
                return io.BytesIO(json.dumps(data).encode())
        for cloud, targets in [(True, ['shc-local/shc-gemma4:64k']),
                               (False, ['shc-local/shc-gemma4:64k', 'unapproved/model'])]:
            with patch.object(hc.urllib.request, 'build_opener', return_value=Client(cloud, targets)):
                with self.assertRaises(RuntimeError):
                    hc.verify_local_route({'INITIAL_PASSWORD': 'SYNTHETIC_NOT_A_SECRET'})

    def test_review_rollback_cannot_deactivate_another_workflow(self):
        calls=[]
        def api(path,body=None,method=None):
            calls.append((path,body));return {'name':'Unrelated existing workflow','active':True}
        with patch.object(review,'runtime_helpers',return_value=(lambda:{review.WORKFLOW_KEY:'CONTROLLED_ONLY'},None)), \
             patch.object(review,'local_api',return_value=api):
            with self.assertRaises(RuntimeError):review.deactivate_review()
        self.assertEqual(calls,[('/workflows/CONTROLLED_ONLY',None)])

    def test_review_rollback_uses_only_scoped_deactivation(self):
        calls=[]
        def api(path,body=None,method=None):
            calls.append((path,body))
            return {'name':review.NAME,'active':len(calls)==1}
        with patch.object(review,'runtime_helpers',return_value=(lambda:{review.WORKFLOW_KEY:'CONTROLLED_ONLY'},None)), \
             patch.object(review,'local_api',return_value=api),patch.object(review,'write_report'):
            result=review.deactivate_review()
        self.assertFalse(result['active'])
        self.assertEqual(calls,[('/workflows/CONTROLLED_ONLY',None),('/workflows/CONTROLLED_ONLY/deactivate',{}),('/workflows/CONTROLLED_ONLY',None)])


if __name__ == '__main__': unittest.main()
