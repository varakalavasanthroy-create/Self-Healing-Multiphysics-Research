"""Fail-closed numerical reference checks. All error quantities are dimensionless.

This is a numerical screen, never contour identity or physical validation.
"""
import math

def check_reference(results, changes, criteria):
    families = {'I', 'II', 'III', 'I_II_III'}
    expected = {(f, level) for f in families for level in range(3)}
    if len(results) != 12 or {(r['family'], r['level']) for r in results} != expected:
        return False
    if len(changes) != 4 or {r['family'] for r in changes} != families:
        return False
    checks = [('K_error_max', 'K_normalized_error_max'),
              ('J_error_max', 'J_relative_error_max'),
              ('K_plateau_max', 'K_plateau_max'),
              ('J_plateau_max', 'J_plateau_max'),
              ('J_vs_native_K_error_max', 'J_vs_K_energy_error_max')]
    for row in results:
        if row['solver_errors'] or row['fracture_warning'] or row['material_ids_from_native_export'] != [1]:
            return False
        for field, limit in checks:
            x = float(row[field])
            if not math.isfinite(x) or x < 0 or x > criteria[limit]:
                return False
    for row in changes:
        for field, limit in [('finest_middle_K_change', 'finest_middle_K_change_max'),
                             ('finest_middle_J_change', 'finest_middle_J_change_max')]:
            x = float(row[field])
            if not math.isfinite(x) or x < 0 or x > criteria[limit]:
                return False
    return True
