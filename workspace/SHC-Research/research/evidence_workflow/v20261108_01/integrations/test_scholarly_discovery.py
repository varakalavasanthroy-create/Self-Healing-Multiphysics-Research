"""Controlled discovery guard tests; no public request, credentials or solver."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scholarly_discovery import discover, query_url, metadata_items
from shc.evidence import EvidenceStore


class Response(io.BytesIO):
    status = 200
    headers = {'X-RateLimit-Remaining': 'SYNTHETIC_BUDGET'}


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.store = EvidenceStore(self.base/'fixture.sqlite')
        self.calls = []

    def tearDown(self): self.temp.cleanup()

    def client(self, payload=None, error=None):
        parent = self
        class Client:
            def open(self, req, timeout):
                parent.calls.append(req)
                if error: raise error
                return Response(json.dumps(payload or {'results': []}).encode())
        return Client()

    def test_public_approval_required_before_any_network_or_reservation(self):
        with self.assertRaisesRegex(ValueError, 'approval required'):
            discover(self.store, 'openalex', 'capsule_mechanics', self.base, opener=self.client())
        self.assertEqual(self.calls, [])
        with self.store.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM searches').fetchone()[0], 0)

    def test_fixed_endpoint_three_results_first_page_and_no_credentials(self):
        result = discover(self.store, 'openalex', 'capsule_mechanics', self.base,
                          approved_public_query=True, opener=self.client())
        req = self.calls[0]; url = urllib.parse.urlsplit(req.full_url)
        params = urllib.parse.parse_qs(url.query)
        self.assertEqual(url.hostname, 'api.openalex.org')
        self.assertEqual(params['per_page'], ['3']); self.assertEqual(params['page'], ['1'])
        self.assertNotIn('cursor', params); self.assertNotIn('api_key', params)
        self.assertIsNone(req.get_header('Authorization'))
        self.assertEqual(result['status'], 'METADATA_RETRIEVED_REVIEW_REQUIRED')
        with self.store.connect() as db:
            self.assertEqual(db.execute('SELECT state FROM searches').fetchone()[0], result['status'])

    def test_failed_auth_request_is_recorded_and_never_retried(self):
        err = urllib.error.HTTPError('https://api.openalex.org/works', 401, 'Fixture auth denial', {}, io.BytesIO(b'{"error":"fixture"}'))
        first = discover(self.store, 'openalex', 'capsule_mechanics', self.base,
                         approved_public_query=True, opener=self.client(error=err))
        second = discover(self.store, 'openalex', 'capsule_mechanics', self.base,
                          approved_public_query=True, opener=self.client())
        self.assertEqual(first['http_status'], 401)
        self.assertEqual(first['status'], 'AUTHORIZATION_REQUIRED')
        self.assertEqual(second['status'], 'DUPLICATE_QUERY_NOT_REPLAYED')
        self.assertEqual(len(self.calls), 1)

    def test_free_form_private_queries_and_unknown_sources_rejected(self):
        for source, topic in [('arbitrary', 'capsule_mechanics'), ('openalex', 'private unpublished results')]:
            with self.assertRaises(ValueError): query_url(source, topic)

    def test_oversized_provider_result_count_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unbounded'):
            metadata_items('openalex', {'results': [{}, {}, {}, {}]})

    def test_metadata_is_not_promoted_to_fulltext_or_target_evidence(self):
        rows = metadata_items('crossref', {'message': {'items': [{
            'DOI': '10.1234/CONTROLLED_FIXTURE', 'title': ['Controlled fixture'],
            'author': [{'given': 'A', 'family': 'Researcher'}],
            'published': {'date-parts': [[2026]]}, 'URL': 'https://doi.org/10.1234/controlled_fixture'}]}})
        self.assertFalse(rows[0]['full_text_retrieved'])
        self.assertEqual(rows[0]['target_material_transfer'], 'NOT_APPROVED')
        self.assertEqual(rows[0]['classification'], 'UNREVIEWED_BIBLIOGRAPHIC_METADATA')


if __name__ == '__main__': unittest.main()
