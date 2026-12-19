"""Stage research archive without importing Git hooks, credentials or caches."""
import csv
import hashlib
import json
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(r'C:\Users\Admin\Downloads\claude_code project.zip')
DEST = ROOT / 'imports' / 'analytical-9e20085dd0f6'


def main():
    rows = []
    with zipfile.ZipFile(SOURCE) as archive:
        if sum(e.file_size for e in archive.infolist()) > 500_000_000:
            raise ValueError('Expanded archive exceeds review limit')
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            parts = PurePosixPath(entry.filename.replace('\\', '/')).parts
            if len(parts) < 2 or any(p in ('..', '.') or ':' in p for p in parts) or parts[0] != 'claude_code project':
                raise ValueError('Unsafe archive path')
            relative = Path(*parts[1:])
            lower = [p.lower() for p in parts]
            excluded = any(p in ('.git', '__pycache__', '.codex', 'node_modules') for p in lower)
            excluded |= relative.suffix.lower() in ('.pem', '.p12', '.key', '.pyc') or relative.name.lower().startswith('.env')
            data = archive.read(entry)
            digest = hashlib.sha256(data).hexdigest()
            rows.append(dict(path=relative.as_posix(), bytes=len(data), sha256=digest, status='excluded' if excluded else 'staged'))
            if not excluded:
                target = DEST / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
                        raise ValueError('Existing import differs; refusing overwrite')
                else:
                    target.write_bytes(data)
    report = ROOT / 'reports' / 'analytical-import'
    report.mkdir(parents=True, exist_ok=True)
    with (report / 'inventory.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=['path', 'bytes', 'sha256', 'status'])
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(), destination=str(DEST), files=len(rows), staged=sum(r['status']=='staged' for r in rows), excluded=sum(r['status']=='excluded' for r in rows))
    (report / 'summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
