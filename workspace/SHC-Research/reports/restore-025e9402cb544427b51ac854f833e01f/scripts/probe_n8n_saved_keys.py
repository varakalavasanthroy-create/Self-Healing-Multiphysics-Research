"""Read-only check of existing local n8n keys; never prints secret values."""
import base64
import hashlib
import json
from pathlib import Path
import sqlite3
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT=Path(__file__).resolve().parents[1]
db=ROOT/'n8n/data/.n8n/database.sqlite'
with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as connection:
    rows=connection.execute('SELECT value FROM deployment_key WHERE algorithm=?',('aes-256-gcm',)).fetchall()
for path in [Path('C:/Users/Admin/.n8n/config'),ROOT/'n8n/data/.n8n/config']:
    key=hashlib.sha256(json.loads(path.read_text())['encryptionKey'].encode()).digest()
    count=0
    for row in rows:
        blob=base64.b64decode(row[0])
        derived=HKDF(algorithm=hashes.SHA256(),length=44,salt=blob[1:33],info=b'n8n-encryption-v1').derive(key)
        try:
            AESGCM(derived[:32]).decrypt(derived[32:],blob[49:]+blob[33:49],None)
            count+=1
        except Exception:
            pass
    print(json.dumps(dict(config_path=str(path),decryptable_keys=count,total=len(rows))))
