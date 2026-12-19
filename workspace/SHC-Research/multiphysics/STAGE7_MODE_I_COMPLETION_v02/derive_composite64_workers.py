"""Derive a pinned 64-child comparison from the verified 16-child workers.

This changes cohesive integration only. It creates no model and launches no app.
"""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def main():
    builder = HERE / 'prepare_composite_g01.py'
    checker = HERE / 'verify_composite_g01.py'
    text = builder.read_text(encoding='utf8')
    for a, b in [('Composite16', 'Composite64'), ('COMPOSITE16', 'COMPOSITE64'),
                 ('composite16', 'composite64')]:
        text = text.replace(a, b)
    for a, b in [('children(2)', 'children(3)'), ('16*881', '64*881'),
                 ('children_per_parent\"]=16', 'children_per_parent\"]=64'),
                 ('on 16 child triangles', 'on 64 child triangles')]:
        text = once(text, a, b)
    assert 'children(3)' in text and 'len(connect)==64*881' in text
    assert 'children_per_parent\"]=64' in text
    out_builder = HERE / 'prepare_composite64.py'
    with out_builder.open('x', encoding='utf8', newline='\n') as f:
        f.write(text)
    check = checker.read_text(encoding='utf8')
    check = once(check, 'from prepare_composite_g01 import HERE, OLD, OUT, SOURCE',
                 'from prepare_composite64 import HERE, OLD, OUT, SOURCE')
    check = check.replace('COMPOSITE16', 'COMPOSITE64').replace('14096', '56384')
    check = once(check, 'return_counts=True)[1]==16', 'return_counts=True)[1]==64')
    out_checker = HERE / 'verify_composite64.py'
    with out_checker.open('x', encoding='utf8', newline='\n') as f:
        f.write(check)
    report = {
        'status': 'PREPARATION_WORKERS_DERIVED_NO_MODEL_CREATED_NO_SOLVE',
        'comparison': '16 versus 64 native child integrations of each unchanged parent TRI6 trace',
        'unchanged': ['solid geometry and trial space', 'PMMA and epoxy properties',
                      'cohesive law and initial stiffness', 'cavity EOS and 50 nm loading'],
        'source_sha256': {p.name: sha(p) for p in (builder, checker)},
        'derived_sha256': {p.name: sha(p) for p in (out_builder, out_checker)},
        'second_full_solve_hypothesis': 'Whole-face onset margin is not an underintegration artifact.',
        'frozen_acceptance': 'verification/COMPOSITE_INTEGRATION_ACCEPTANCE.md',
        'screen': '5% local-metric integration difference plus all inherited equilibrium/gap/EOS checks',
        'half_stiffness_model': 'Prepared only; distinct unexecuted specimen sensitivity.',
        'physical_stage7_admitted': False,
    }
    with (HERE / 'COMPOSITE64_WORKER_DERIVATION.json').open('x', encoding='utf8') as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
