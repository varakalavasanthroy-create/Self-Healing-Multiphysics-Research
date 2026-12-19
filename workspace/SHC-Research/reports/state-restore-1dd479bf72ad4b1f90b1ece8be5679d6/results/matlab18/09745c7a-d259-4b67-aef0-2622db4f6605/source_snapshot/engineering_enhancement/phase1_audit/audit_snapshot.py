"""Read-only input inventory and independent Phase-1 arithmetic checks.

Writes only alongside this script. Does not run or edit the production model.
The inventory proves availability/integrity, not semantic or physical validation.
"""
from pathlib import Path
import csv
import hashlib
import json
import math
from collections import Counter

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent.parent
PRODUCTION = WORKSPACE.parent / 'matlab' / 'SelfHealingMicrocapsule_PHASE0_PHASE10_v2'
PAPERS = WORKSPACE.parent / 'papers'
PROMPT = Path('C:/Users/vasan/OneDrive/文档/Downloads/prompt.md')
EXCLUDED_PARTS = {'.git', '__pycache__', '.venv', 'node_modules', 'slprj'}


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def main():
    rows = []
    failures = []
    for label, root in [('workspace', WORKSPACE), ('production', PRODUCTION), ('papers', PAPERS)]:
        for path in sorted(root.rglob('*')):
            rel = path.relative_to(root)
            if any(part in EXCLUDED_PARTS for part in rel.parts):
                continue
            if label == 'workspace' and path.is_relative_to(HERE):
                continue
            if not path.is_file():
                continue
            try:
                rows.append({'root': label, 'path': rel.as_posix(), 'bytes': path.stat().st_size,
                             'extension': path.suffix.lower(), 'sha256': digest(path)})
            except OSError as exc:
                failures.append({'root': label, 'path': rel.as_posix(), 'error': str(exc)})
    with (HERE / 'INPUT_INVENTORY.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=['root', 'path', 'bytes', 'extension', 'sha256'])
        writer.writeheader()
        writer.writerows(rows)

    original = list(csv.DictReader((WORKSPACE / 'analysis/source_inventory.csv').open(encoding='utf-8-sig')))
    changes = []
    for row in original:
        path = WORKSPACE / row['Path']
        if not path.is_file() or digest(path).lower() != row['SHA256'].lower():
            changes.append(row['Path'])

    malformed = []
    for row in rows:
        if row['root'] != 'workspace' or row['extension'] != '.csv':
            continue
        path = WORKSPACE / row['path']
        try:
            records = list(csv.reader(path.open(newline='', encoding='utf-8-sig')))
            if records:
                bad = [i for i, record in enumerate(records[1:], 2)
                       if record and len(record) != len(records[0])]
                if bad:
                    malformed.append({'path': row['path'], 'header_width': len(records[0]),
                                      'bad_record_numbers': bad})
        except (OSError, UnicodeError, csv.Error) as exc:
            failures.append({'path': row['path'], 'csv_error': str(exc)})

    b, h = 20.14e-6, 2.38e-6
    a = b-h
    exact_shell = 4*math.pi*(b**3-a**3)/3
    thin_shell = 4*math.pi*b*b*h
    E, nu, KI = 3.40e9, .35, .766*.55e6
    Eprime = E/(1-nu**2)
    k_consistent = 8*KI/(Eprime*math.sqrt(2*math.pi))
    k_existing = 26e-6/math.sqrt(.005)
    # Exact boundary tractions for a separate arbitrary pressure benchmark.
    pi, po = 5e6, 2e6
    A = (pi*a**3-po*b**3)/(b**3-a**3)
    B = (pi-po)*a**3*b**3/(b**3-a**3)
    inner_residual = A-B/a**3+pi
    outer_residual = A-B/b**3+po
    residual_scale = max(pi, po)
    calculations = {
        'geometry': {'b_m': b, 'a_m': a, 'h_m': h, 'core_volume_m3': 4*math.pi*a**3/3,
                     'exact_shell_volume_m3': exact_shell,
                     'thin_shell_relative_excess': thin_shell/exact_shell-1},
        'population': {'H_m': 400e-6, 'nominal_D_m': 2*b,
                       'corrected_to_old_normalization_ratio_at_nominal_D': 400e-6/(2*b)},
        'COD': {'KI_Pa_sqrt_m': KI, 'Eprime_Pa': Eprime,
                'consistent_k_sqrt_m': k_consistent, 'existing_k_sqrt_m': k_existing,
                'existing_relative_excess': k_existing/k_consistent-1},
        'Lame_pressure_boundary_check': {'pi_Pa': pi, 'po_Pa': po,
                                       'normalized_inner_residual': inner_residual/residual_scale,
                                       'normalized_outer_residual': outer_residual/residual_scale},
        'reference_weibull_probability': -math.expm1(-1),
        'scope': 'Independent arithmetic/identity checks; no production regression, FEA or experiments run.'}
    assert abs(inner_residual/residual_scale) < 1e-12
    assert abs(outer_residual/residual_scale) < 1e-12
    summary = {'prepared_date': '2026-10-30',
               'input_prompt': {'path': str(PROMPT), 'sha256': digest(PROMPT)},
               'files_by_root': dict(Counter(row['root'] for row in rows)),
               'production_matlab_files': sum(row['root']=='production' and row['extension']=='.m' for row in rows),
               'excluded_parts': sorted(EXCLUDED_PARTS),
               'original_inventory_count': len(original), 'original_files_changed': changes,
               'malformed_workspace_csvs': malformed, 'read_failures': failures}
    (HERE / 'AUDIT_SNAPSHOT.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    (HERE / 'INDEPENDENT_CHECKS.json').write_text(json.dumps(calculations, indent=2), encoding='utf-8')
    print(json.dumps({'files_by_root': summary['files_by_root'],
                      'production_matlab_files': summary['production_matlab_files'],
                      'original_files_changed': changes,
                      'malformed_csv_files': len(malformed), 'read_failures': len(failures),
                      'independent_checks': calculations}, indent=2))


if __name__ == '__main__':
    main()
