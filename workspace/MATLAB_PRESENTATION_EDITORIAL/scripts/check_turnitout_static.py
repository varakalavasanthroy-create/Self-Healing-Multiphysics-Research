"""Serve the GitHub checkout locally and check its published static page."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.request import ProxyHandler, build_opener

root = Path(__file__).resolve().parents[1]
checkout = root / 'tool_review/AhmadHassan-BTed'
handler = partial(SimpleHTTPRequestHandler, directory=str(checkout))

with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f'http://127.0.0.1:{server.server_port}/badge-preview.html'
        with build_opener(ProxyHandler({})).open(url, timeout=8) as response:
            status = response.status
            body = response.read()
        assert status == 200 and body == (checkout / 'badge-preview.html').read_bytes()
    finally:
        server.shutdown()
        thread.join()

receipt = {
    'static_asset': 'badge-preview.html',
    'status': status,
    'method': 'Local HTTP smoke test',
    'rewriting_available_in_checkout': False,
    'hosted_endpoint_used': False,
}
(root / 'editorial_runs/turnitout_static.json').write_text(
    json.dumps(receipt, indent=2) + '\n', encoding='utf-8'
)
print('Turnitout checkout served its static page over loopback.')
