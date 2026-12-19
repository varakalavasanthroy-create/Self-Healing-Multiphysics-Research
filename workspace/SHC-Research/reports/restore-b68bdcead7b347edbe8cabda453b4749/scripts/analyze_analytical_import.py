"""Produce a complete file index and bounded static checks, not code certification."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'imports' / 'analytical-9e20085dd0f6'
REPORT = ROOT / 'reports' / 'analytical-import'
TEXT = {'.m', '.py', '.md', '.json', '.csv', '.txt', '.inp', '.ps1', '.toml', '.js', '.mjs', '.cjs', '.html'}


def main():
    rows, findings = [], []
    counts, groups, names = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for item in sorted(SOURCE.rglob('*')):
        if not item.is_file():
            continue
        rel = item.relative_to(SOURCE).as_posix()
        ext = item.suffix.lower()
        counts[ext] += 1; groups[rel.split('/')[0]] += 1
        data = item.read_bytes()
        text = data.decode('utf-8-sig', errors='replace') if ext in TEXT else ''
        lines = text.splitlines()
        heading = next((s.strip().lstrip('#% ') for s in lines[:25] if s.strip().startswith(('#', '%'))), '')
        rows.append(dict(path=rel, extension=ext, bytes=len(data), lines=len(lines) if text else '', sha256=hashlib.sha256(data).hexdigest(), first_description=heading[:220]))
        if ext == '.m':
            names[item.stem].append(rel)
        if ext in ('.m', '.py', '.ps1', '.json'):
            for number, line in enumerate(lines, 1):
                categories = []
                if re.search(r'[A-Za-z]:[\\/]', line): categories.append('machine-specific-path-review')
                if re.search(r'\b(syms|matlabFunction|sym)\s*\(', line) or re.search(r'\bsyms\s', line): categories.append('symbolic-dependency')
                if re.search(r'\b(fmincon|gamultiobj|sobolset|binornd|sim|createpde)\s*\(', line): categories.append('optional-toolbox-review')
                if re.search(r'\b(system|subprocess|Popen|webwrite|webread|sendmail)\b', line): categories.append('external-execution-or-network-review')
                for category in categories:
                    # Never quote arbitrary configuration or potential secret values.
                    findings.append(dict(path=rel, line=number, category=category))
    for filename, content, fields in [('file_analysis.csv', rows, list(rows[0])), ('static_findings.csv', findings, ['path','line','category'])]:
        with (REPORT / filename).open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows(content)
    summary = dict(staged_files=len(rows), extension_counts=dict(counts), top_level_counts=dict(groups),
                   duplicate_matlab_names={k:v for k,v in names.items() if len(v)>1},
                   static_findings_by_category=dict(collections.Counter(f['category'] for f in findings)),
                   scope='All staged files indexed; text scanned; semantic review limited to audit report. Binary media not individually visually reviewed.')
    (REPORT / 'static_summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k!='duplicate_matlab_names'}, indent=2))


if __name__ == '__main__':
    main()
