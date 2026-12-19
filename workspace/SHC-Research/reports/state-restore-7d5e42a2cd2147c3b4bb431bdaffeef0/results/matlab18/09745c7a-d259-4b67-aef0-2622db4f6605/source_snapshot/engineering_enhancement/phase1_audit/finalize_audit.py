"""Assemble coverage and read-only handover checks for the Phase-1 audit.

Review allocation is documented in the reports; hashing is not semantic review.
Only files alongside this script are written.
"""
from pathlib import Path
import csv
import hashlib
import json
import re
from collections import Counter

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
PRODUCTION = WORKSPACE.parent / 'matlab/SelfHealingMicrocapsule_PHASE0_PHASE10_v2'
PAPERS = WORKSPACE.parent / 'papers'


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path, rows, fields):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    with (HERE/'INPUT_INVENTORY.csv').open(encoding='utf-8') as handle:
        inventory = list(csv.DictReader(handle))
    source_rows = []
    for row in inventory:
        if row['root'] != 'production' or row['extension'] != '.m':
            continue
        if row['path'].startswith('simulink/'):
            reviewer, report = 'root', 'SUPPLEMENTAL_SOURCE_AUDIT.md'
        elif row['path'].startswith('phase9/'):
            reviewer, report = 'phase1_documents; root line checks', 'SUPPLEMENTAL_SOURCE_AUDIT.md'
        else:
            reviewer, report = 'phase1_core_audit', 'CORE_AUDIT.md'
        path = PRODUCTION/row['path']
        source_rows.append({'Path': row['path'], 'Bytes': row['bytes'],
                            'Lines': len(path.read_text(encoding='utf-8-sig').splitlines()),
                            'SHA256': row['sha256'], 'Reviewer': reviewer,
                            'Review_Depth': 'Full source reading reported by allocated reviewer; not code execution',
                            'Report': report})
    fields = ['Path', 'Bytes', 'Lines', 'SHA256', 'Reviewer', 'Review_Depth', 'Report']
    write_csv(HERE/'CORE_SOURCE_COVERAGE.csv', source_rows, fields)

    additive = []
    for root in [WORKSPACE/'04_matlab_core', HERE.parent/'matlab']:
        for path in sorted(root.rglob('*.m')):
            additive.append({'Path': path.relative_to(WORKSPACE).as_posix(),
                             'Bytes': path.stat().st_size,
                             'Lines': len(path.read_text(encoding='utf-8-sig').splitlines()),
                             'SHA256': sha(path), 'Reviewer': 'root',
                             'Review_Depth': 'Full source reading in current audit; earlier runtime tests reused',
                             'Report': 'SUPPLEMENTAL_SOURCE_AUDIT.md'})
    write_csv(HERE/'ENHANCEMENT_SOURCE_COVERAGE.csv', additive, fields)

    changed, unreadable = [], []
    roots = {'workspace': WORKSPACE, 'production': PRODUCTION, 'papers': PAPERS}
    for row in inventory:
        path = roots[row['root']]/row['path']
        try:
            if sha(path) != row['sha256']:
                changed.append({'root': row['root'], 'path': row['path']})
        except OSError as exc:
            unreadable.append({'path': str(path), 'error': str(exc)})
    snapshot = json.loads((HERE/'AUDIT_SNAPSHOT.json').read_text(encoding='utf-8'))
    prompt_unchanged = sha(Path(snapshot['input_prompt']['path'])) == snapshot['input_prompt']['sha256']

    required = ['README.md', 'CORE_AUDIT.md', 'DOCUMENT_LITERATURE_AUDIT.md',
                'MODE_EXTENSION_PLAN.md', 'SUPPLEMENTAL_SOURCE_AUDIT.md',
                'PRIORITIZED_ACTION_PLAN.md', 'EVIDENCE_MATRIX.csv',
                'CORE_SOURCE_COVERAGE.csv', 'ENHANCEMENT_SOURCE_COVERAGE.csv',
                'DOCUMENT_REVIEW_COVERAGE.csv', 'INDEPENDENT_CHECKS.json']
    missing = [name for name in required if not (HERE/name).is_file()]
    # These outputs link to each other. Create provisional real files before
    # checking their paths, then replace them with complete results below.
    handover = HERE/'HANDOVER_VERIFICATION.json'
    if not handover.exists():
        handover.write_text(json.dumps({'status': 'PREPARING'}), encoding='utf-8')
    manifest_path = HERE/'PHASE1_MANIFEST.csv'
    if not manifest_path.exists():
        preliminary = [{'Path': p.name, 'Bytes': p.stat().st_size, 'SHA256': sha(p),
                        'Change': 'New Phase-1 audit artifact; original source preserved'}
                       for p in sorted(HERE.iterdir()) if p.is_file() and p!=manifest_path]
        write_csv(manifest_path, preliminary, ['Path', 'Bytes', 'SHA256', 'Change'])
    broken_links = []
    for doc in HERE.glob('*.md'):
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', doc.read_text(encoding='utf-8')):
            target = target.strip('<>')
            if target.startswith(('http:', 'https:', '#', 'mailto:')):
                continue
            target = target.split('#', 1)[0]
            if target and not (doc.parent/target).exists():
                broken_links.append({'document': doc.name, 'target': target})
    csv_errors, csv_counts = [], {}
    for path in HERE.glob('*.csv'):
        if path.name == 'PHASE1_MANIFEST.csv':
            continue
        with path.open(newline='', encoding='utf-8-sig') as handle:
            records = list(csv.reader(handle))
        csv_counts[path.name] = max(len(records)-1, 0)
        for number, record in enumerate(records[1:], 2):
            if len(record) != len(records[0]):
                csv_errors.append({'path': path.name, 'record': number})
    check = {'date': '2026-10-30', 'input_files_checked': len(inventory),
             'changed_inputs': changed, 'unreadable_inputs': unreadable,
             'master_prompt_unchanged': prompt_unchanged,
             'original_archive_files_unchanged': not snapshot['original_files_changed'],
             'source_coverage_counts': dict(Counter(row['Reviewer'] for row in source_rows)),
             'csv_data_rows': csv_counts, 'phase1_csv_schema_errors': csv_errors,
             'missing_required_files': missing, 'broken_local_markdown_links': broken_links,
             'matlab_tests_run_in_phase1': False, 'ansys_fluent_run_in_phase1': False,
             'experimental_validation_performed': False,
             'status': 'PASSED' if not (changed or unreadable or missing or broken_links or csv_errors)
                       and prompt_unchanged and len(source_rows)==128 and len(additive)==10 else 'NEEDS_WORK',
             'scope': 'Artifact completeness, input integrity and CSV/link checks only; not physical validation.'}
    (HERE/'HANDOVER_VERIFICATION.json').write_text(json.dumps(check, indent=2), encoding='utf-8')

    manifest = [{'Path': p.name, 'Bytes': p.stat().st_size, 'SHA256': sha(p),
                 'Change': 'New Phase-1 audit artifact; original source preserved'}
                for p in sorted(HERE.iterdir()) if p.is_file() and p.name!='PHASE1_MANIFEST.csv']
    write_csv(HERE/'PHASE1_MANIFEST.csv', manifest, ['Path', 'Bytes', 'SHA256', 'Change'])
    print(json.dumps(check, indent=2))
    assert check['status']=='PASSED', 'Handover checks failed; inspect retained JSON.'


if __name__ == '__main__':
    main()
