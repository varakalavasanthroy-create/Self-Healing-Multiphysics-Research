"""Bounded public bibliographic discovery, never full-text or physical evidence.

No credentials, account creation, arbitrary URLs, uploads, cursor paging or
automatic retries. A proposal may search only the approved public topic presets.
Every attempted query consumes EvidenceStore's durable provider search budget;
even a failed call requires review rather than an automatic replay.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

# Support the existing project's direct-script execution convention.
ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from shc.evidence import EvidenceStore, PACKAGE, canonical

PUBLIC_TOPICS = {
    'capsule_mechanics': 'PMMA microcapsule epoxy crack interaction',
    'wetting_transport': 'DCPD epoxy capillary wetting crack filling',
    'healing_recovery': 'DCPD epoxy microcapsule fracture recovery',
}
MAX_RESULTS = 3
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
SEARCH_BUDGET = 3


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, 'Redirect refused', headers, fp)


def query_url(source: str, topic: str) -> tuple[str, str]:
    if topic not in PUBLIC_TOPICS: raise ValueError('An approved public topic preset is required')
    query = PUBLIC_TOPICS[topic]
    if source == 'openalex':
        return query, 'https://api.openalex.org/works?' + urllib.parse.urlencode({
            'search': query, 'per_page': MAX_RESULTS, 'page': 1,
            'select': 'id,doi,display_name,authorships,publication_year,primary_location,open_access'})
    if source == 'crossref':
        return query, 'https://api.crossref.org/works?' + urllib.parse.urlencode({
            'query.bibliographic': query, 'rows': MAX_RESULTS, 'offset': 0,
            'select': 'DOI,title,author,published,container-title,URL,link,type'})
    raise ValueError('Only public OpenAlex and Crossref discovery is allowed')


def metadata_items(source: str, data: dict) -> list[dict]:
    rows = data.get('results') if source == 'openalex' else data.get('message', {}).get('items')
    if not isinstance(rows, list) or len(rows) > MAX_RESULTS:
        raise ValueError('Provider returned missing or unbounded metadata results')
    result = []
    for row in rows:
        if not isinstance(row, dict): raise ValueError('Metadata item must be an object')
        if source == 'openalex':
            doi = row.get('doi')
            title = row.get('display_name')
            authors = [a.get('author', {}).get('display_name', '') for a in row.get('authorships', [])]
            year = row.get('publication_year')
            record_url = row.get('id')
        else:
            doi = row.get('DOI')
            title = next(iter(row.get('title') or []), '')
            authors = [' '.join([a.get('given', ''), a.get('family', '')]).strip() for a in row.get('author', [])]
            year = (row.get('published', {}).get('date-parts') or [[None]])[0][0]
            record_url = row.get('URL')
        if doi: doi = str(doi).removeprefix('https://doi.org/').lower()
        result.append({'doi': doi, 'title': title, 'authors': authors, 'year': year,
                       'record_url': record_url, 'discovery_source': source,
                       'classification': 'UNREVIEWED_BIBLIOGRAPHIC_METADATA',
                       'full_text_retrieved': False, 'target_material_transfer': 'NOT_APPROVED'})
    return result


def discover(store: EvidenceStore, source: str, topic: str, output_dir: Path,
             *, approved_public_query: bool = False, opener=None) -> dict:
    if approved_public_query is not True:
        raise ValueError('Explicit public-topic approval required; private content is never sent')
    query, url = query_url(source, topic)
    if not store.reserve_search(query, source, SEARCH_BUDGET):
        return {'status': 'DUPLICATE_QUERY_NOT_REPLAYED', 'source': source,
                'topic': topic, 'request_sent': False}
    query_id = hashlib.sha256((source + '\n' + query.casefold()).encode()).hexdigest()
    # Make each artifact directory unique and refuse replacement of prior evidence.
    folder = Path(output_dir) / (source + '-' + uuid.uuid4().hex)
    folder.mkdir(parents=True, exist_ok=False)
    result = {'schema_version': 1, 'execution_id': folder.name,
              'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'software_version': 'Python ' + sys.version.split()[0],
              'source': source, 'topic': topic, 'public_query': query,
              'source_url': url, 'request_method': 'GET', 'max_results': MAX_RESULTS,
              'page': 1, 'automatic_retries': 0, 'authentication': 'NONE',
              'claim_scope': 'Metadata discovery only; not downloaded papers or verified properties',
              'request_sent': True, 'http_status': None, 'status': 'OUTCOME_UNKNOWN',
              'items': []}
    client = opener or urllib.request.build_opener(NoRedirect())
    headers = {'User-Agent': 'SHC-Public-Scholarly-Discovery/1.0', 'Accept': 'application/json'}
    raw = b''
    try:
        with client.open(urllib.request.Request(url, headers=headers), timeout=25) as response:
            result['http_status'] = response.status
            result['rate_limit'] = {k: response.headers[k] for k in (
                'X-RateLimit-Limit', 'X-RateLimit-Remaining', 'X-RateLimit-Credits-Used',
                'X-RateLimit-Reset', 'Retry-After') if k in response.headers}
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES: raise ValueError('Metadata response exceeds byte bound')
        data = json.loads(raw)
        if not isinstance(data, dict): raise ValueError('Metadata root must be an object')
        result['items'] = metadata_items(source, data)
        result['status'] = 'METADATA_RETRIEVED_REVIEW_REQUIRED'
    except urllib.error.HTTPError as exc:
        result['http_status'] = exc.code
        raw = exc.read(MAX_RESPONSE_BYTES)
        result['status'] = 'AUTHORIZATION_REQUIRED' if exc.code in {401,403} else 'HTTP_ERROR_REVIEW_REQUIRED'
        result['error_category'] = 'HTTP_' + str(exc.code)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        result['status'] = 'NETWORK_ERROR_REVIEW_REQUIRED'
        result['error_category'] = type(exc).__name__
    except (ValueError, TypeError) as exc:
        result['status'] = 'INVALID_METADATA_REVIEW_REQUIRED'
        result['error_category'] = type(exc).__name__
    if raw:
        raw_path = folder / 'provider_response.bin'
        raw_path.write_bytes(raw)
        result.update(raw_response_path=str(raw_path), raw_response_sha256=hashlib.sha256(raw).hexdigest())
    result_path = folder / 'discovery_result.json'
    result_path.write_text(json.dumps(result, indent=2), encoding='utf-8')
    # Search reservations are a separate durable anti-loop ledger, not scientific jobs.
    # Only Prefect reserves numerical job states through the existing job interface.
    with store.connect() as db:
        db.execute('UPDATE searches SET state=? WHERE id=? AND state=?',
                   (result['status'], query_id, 'RESERVED'))
    return dict(result, result_path=str(result_path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', choices=['openalex','crossref'], required=True)
    parser.add_argument('--topic', choices=list(PUBLIC_TOPICS), required=True)
    parser.add_argument('--approved-public-query', action='store_true')
    args = parser.parse_args()
    result = discover(EvidenceStore(PACKAGE/'research.sqlite'), args.source, args.topic,
                      PACKAGE/'sources/discovery', approved_public_query=args.approved_public_query)
    print(json.dumps({k: result.get(k) for k in ['status','http_status','source','request_sent','result_path']}))
    raise SystemExit(0 if result['status'] in {'METADATA_RETRIEVED_REVIEW_REQUIRED','DUPLICATE_QUERY_NOT_REPLAYED'} else 2)


if __name__ == '__main__': main()
