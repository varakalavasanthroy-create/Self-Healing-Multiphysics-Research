"""Read-only verification of portable evidence, optionally native external files."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify(package, native=False):
    with zipfile.ZipFile(package) as z:
        assert z.testzip() is None, 'ZIP CRC failure'
        manifest=json.loads(z.read('SHA256_MANIFEST.json'))
        expected={x['path'] for x in manifest['files']}|{'SHA256_MANIFEST.json'}
        assert set(z.namelist())==expected, 'Unexpected or missing package members'
        for row in manifest['files']:
            value=z.read(row['path'])
            assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256'],row['path']
        count=len(manifest['files'])
        references=json.loads(z.read('NATIVE_EXECUTION_MANIFEST.json'))['files']
    if native:
        for row in references:
            p=Path(row['path'])
            assert p.is_file() and p.stat().st_size==row['bytes'] and digest(p)==row['sha256'],row['path']
    return {'status':'PASS','portable_file_hashes_verified':count,'zip_crc_verified':True,
            'native_external_hashes_verified':len(references) if native else 0,
            'native_external_files_indexed':len(references),
            'package_sha256':digest(package),'solver_launched':False}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--package',type=Path,default=Path(__file__).resolve().with_name('REPRODUCIBLE_EVIDENCE_PACKAGE.zip'))
    p.add_argument('--native',action='store_true',help='Also hash referenced large native files read-only.')
    opts=p.parse_args();print(json.dumps(verify(opts.package,opts.native),indent=2))
