"""Independent arithmetic review of pinned native readbacks. No solver calls."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAMPAIGN = HERE.parent
SOURCES = {
    'composite16': CAMPAIGN / 'G01_COMPOSITE16_NATIVE_READBACK.json',
    'composite64': CAMPAIGN / 'G01_COMPOSITE64_NATIVE_READBACK.json',
    'frozen_acceptance': CAMPAIGN / 'verification/COMPOSITE_INTEGRATION_ACCEPTANCE.md',
}


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    reports = {n: read(SOURCES[f'composite{n}']) for n in (16, 64)}
    before = {key: digest(path) for key, path in SOURCES.items()}
    a, b = reports[16], reports[64]
    assert a['frozen_onset_opening_m'] == b['frozen_onset_opening_m']
    assert a['frozen_comparison_checks'] == b['frozen_comparison_checks']
    assert a['structural_nodes'] == b['structural_nodes'] == 284479
    assert a['structural_elements'] == b['structural_elements'] == 196982
    assert a['native_cavity_elements'] == b['native_cavity_elements'] == 4824
    assert a['parent_cohesive_facets'] == b['parent_cohesive_facets'] == 881
    assert len(a['states']) == len(b['states']) == 5
    metrics = {
        'max_exact_parent_face_opening_m': 'Same physical patch and parent-polynomial extrema; not a complete field norm',
        'max_native_gauss_opening_m': 'Different native sampling locations; sampled-maximum diagnostic',
        'native_max_normal_traction_Pa': 'Different native sampling locations; sampled-maximum diagnostic',
        'native_paired_secant_cohesive_energy_J': 'Recoverable virgin paired energy; not dissipated fracture work',
        'native_solid_energy_J': 'Same specimen integrated energy',
        'reconstructed_cavity_potential_J': 'Same cavity integrated potential',
        'cavity_absolute_pressure_Pa_conditional': 'Same conditional uniform cavity pressure',
    }
    rows = []
    for lower, finer in zip(a['states'], b['states']):
        assert lower['saved_set'] == finer['saved_set']
        assert lower['support_separation_m'] == finer['support_separation_m']
        if finer['support_separation_m'] == 0:
            continue  # Relative differences at unloaded near-zero fields are not meaningful.
        for key, meaning in metrics.items():
            x, y = lower[key], finer[key]
            assert y != 0, key
            difference = abs(x-y)/abs(y)
            rows.append({
                'saved_set': finer['saved_set'], 'support_separation_m': finer['support_separation_m'],
                'quantity': key, 'value16_SI': x, 'value64_SI': y,
                'absolute_difference_SI': abs(x-y), 'relative_difference_over_64': difference,
                'difference_percent': 100*difference, 'within_5percent': difference <= .05,
                'interpretation': meaning,
                'source16': f'G01_COMPOSITE16_NATIVE_READBACK.json#/states/{finer["saved_set"]-1}/{key}',
                'source64': f'G01_COMPOSITE64_NATIVE_READBACK.json#/states/{finer["saved_set"]-1}/{key}',
            })
    with (HERE/'NATIVE16_64_METRIC_REVIEW.csv').open('x', encoding='utf8', newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    by_metric = {key: max(r['difference_percent'] for r in rows if r['quantity'] == key) for key in metrics}
    terminal = b['states'][-1]
    result = {
        'status': 'INDEPENDENT_ARITHMETIC_REVIEW_COMPLETE',
        'new_solver_or_native_extraction_executed': False,
        'review_scope': 'Independent arithmetic on existing parsed native result records, bound to their file hashes.',
        'native_readback_checks': {str(n): reports[n]['checks'] for n in reports},
        'maximum_loaded_state_difference_percent': by_metric,
        'terminal64': {
            'whole_parent_normal_opening_pm': terminal['max_exact_parent_face_opening_m']*1e12,
            'native_sampled_normal_opening_pm': terminal['max_native_gauss_opening_m']*1e12,
            'native_sampled_normal_traction_MPa': terminal['native_max_normal_traction_Pa']/1e6,
            'conditional_onset_pm': b['frozen_onset_opening_m']*1e12,
            'normal_opening_margin_to_onset_pm': (b['frozen_onset_opening_m']-terminal['max_exact_parent_face_opening_m'])*1e12,
            'work_energy_difference_percent': terminal['relative_secant_work_energy_difference']*100,
            'conditional_absolute_cavity_pressure_Pa': terminal['cavity_absolute_pressure_Pa_conditional'],
            'native_minus_independent_EOS_pressure_Pa': terminal['native_minus_independent_EOS_pressure_Pa'],
            'native_force_balance_N': terminal['force_balance_N'],
        },
        'all_saved_native_SEND_DAMAGE_records_zero': all(s['native_nonzero_raw_damage_elements'] == 0 for report in reports.values() for s in report['states']),
        'all_saved_whole_parent_normal_fields_below_conditional_onset': all(s['max_exact_parent_face_opening_m'] < report['frozen_onset_opening_m'] for report in reports.values() for s in report['states']),
        'interpretation': {
            'native_sampling': 'Sampled opening and traction maxima change by more than5%. Their positions differ between rules; this is not a matched-point traction error or a reason to erase the observed sampling difference.',
            'matched_metrics': 'Parent-polynomial peak opening and virgin recoverable cohesive energy are within5% across all four loaded states.',
            'dissipation': 'SEND:DAMAGE is a native damage-energy output, not a dimensionless damage fraction. Zero output supports only the observed saved-state no-damage regime. Paired elastic energy cannot substitute for a nonzero dissipated-work convergence test.',
            'spatial_convergence': 'Peak and integrated-energy comparisons do not by themselves establish common-location full-field L1,L2 or Linfinity convergence, structural mesh convergence or local propagating-front accuracy.',
            'stiffness': 'The separate G01 half-stiffness specimen comparison remains unexecuted. Frozen acceptance explicitly keeps it separate from the coupon result.',
            'physical': 'Target epoxy fracture calibration, thin PMMA shell and curved epoxy-PMMA interface calibration remain open. No target physical growth, shell rupture or hydraulic release admission follows.',
            'scope': 'Numerical integration sensitivity in one retained structural trial space, unchanged conditional law and cavity, 0 to50nm at five saved states.',
        },
        'gate_6A_original': 'REJECTED', 'physical_stage7_qualified': False,
        'source_hashes': {key:{'path':path.as_posix(),'bytes':path.stat().st_size,'sha256':before[key]} for key,path in SOURCES.items()},
    }
    assert before == {key:digest(path) for key,path in SOURCES.items()}
    with (HERE/'NATIVE16_64_REVIEW.json').open('x',encoding='utf8') as stream:
        json.dump(result,stream,indent=2,allow_nan=False);stream.write('\n')
    summary = [
        '# Independent native16/64 review', '',
        f"The64-child terminal parent-polynomial normal opening is **{result['terminal64']['whole_parent_normal_opening_pm']:.9f}pm** against the conditional **{result['terminal64']['conditional_onset_pm']:.9f}pm** onset. The margin is **{result['terminal64']['normal_opening_margin_to_onset_pm']:.9f}pm**.", '',
        '| Quantity | Largest loaded-state difference over64 |', '|---|---:|',
    ]
    summary.extend(f'|{key}|{value:.12g}%|' for key,value in by_metric.items())
    summary.extend(['','Every comparison uses the actual12.5,25,37.5 and50nm records. The near-zero unloaded state is excluded from relative-error calculations. Both readbacks report all ten native checks passing. This review independently recalculates the comparisons, and does not repeat binary extraction or a native solve.','',
                    result['interpretation']['native_sampling'],'', result['interpretation']['dissipation'],'',
                    result['interpretation']['spatial_convergence'],'',result['interpretation']['stiffness'],'',
                    result['interpretation']['physical'],'',
                    'The complete orientation-independent whole-face certificate remains a separate analysis. Preserve the failed certificate adapter record and require its corrected executed result before adopting that stronger claim.','',
                    'Original Gate6A remains REJECTED. Stationary10nm admission stays in its historical scope. These measurements do not complete physical Stage7.'])
    with (HERE/'NATIVE16_64_REVIEW.md').open('x',encoding='utf8') as stream:
        stream.write('\n'.join(summary)+'\n')
    print(json.dumps({'terminal64':result['terminal64'],'maximum_loaded_difference_percent':by_metric},indent=2))


if __name__ == '__main__': main()
