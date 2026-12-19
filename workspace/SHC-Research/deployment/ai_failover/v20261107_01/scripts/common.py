"""Private local configuration helpers. DPAPI uses the current Windows user."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
import datetime
import os, subprocess, uuid
from contextlib import contextmanager

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parents[2]
PRIVATE = BASE / 'private'

class Blob(ctypes.Structure):
    _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_ubyte))]

def dpapi(data, encrypt=False):
    buf = ctypes.create_string_buffer(data)
    source = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte)))
    dest = Blob()
    if encrypt:
        ok = ctypes.windll.crypt32.CryptProtectData(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(dest))
    else:
        ok = ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(dest))
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(dest.data, dest.size)
    finally:
        ctypes.windll.kernel32.LocalFree(dest.data)

def secrets():
    values = {}
    ns = {'p': 'http://schemas.microsoft.com/powershell/2004/04'}
    for entry in ET.parse(PRIVATE / 'runtime-secrets.xml').findall('.//p:En', ns):
        key = entry.find('p:S', ns).text
        values[key] = dpapi(bytes.fromhex(entry.find('p:SS', ns).text)).decode('utf-16-le')
    extra = PRIVATE / 'extra-secrets.json'
    if extra.exists():
        values.update({k: dpapi(bytes.fromhex(v)).decode() for k, v in json.loads(extra.read_text()).items()})
    return values

def store_secret(name, value):
    path = PRIVATE / 'extra-secrets.json'
    d = json.loads(path.read_text()) if path.exists() else {}
    d[name] = dpapi(value.encode(), True).hex()
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(d, indent=2))
    tmp.replace(path)

def request(path, body=None, method=None, key=None, timeout=120):
    headers = {'Content-Type': 'application/json'}
    if key:
        headers['Authorization'] = 'Bearer ' + key
    req = urllib.request.Request('http://127.0.0.1:20128' + path,
        data=None if body is None else json.dumps(body).encode(), headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)

def save(name, data):
    path = BASE / 'reports' / name
    if path.exists() and name not in {'status.json','supervisor-status.json','monitor-error.json'}:
        history=BASE/'reports/history';history.mkdir(exist_ok=True)
        stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        (history/(stamp+'-'+path.name)).write_bytes(path.read_bytes())
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2), encoding='utf-8')
    tmp.replace(path)

@contextmanager
def protected_transfer(content):
    """Temporary handoff to the installed OpenClaw Windows identity; no broader ACL is changed."""
    parent=Path('C:/Users/Public/SHC-Research-AI/workspace/.requests')
    parent.mkdir(exist_ok=True)
    directory=parent/('SHC-Private-Handoff-'+uuid.uuid4().hex)
    directory.mkdir();path=directory/'input.txt'
    user=os.environ['USERDOMAIN']+'\\'+os.environ['USERNAME']
    app_user=os.environ['USERDOMAIN']+'\\Z3-F9'
    try:
        subprocess.run(['icacls',str(directory),'/inheritance:r','/grant:r',user+':(OI)(CI)F',
            'SYSTEM:(OI)(CI)F',app_user+':(OI)(CI)RX'],check=True,capture_output=True)
        path.write_text(content,encoding='utf-8')
        yield path
    finally:
        path.unlink(missing_ok=True);directory.rmdir()
