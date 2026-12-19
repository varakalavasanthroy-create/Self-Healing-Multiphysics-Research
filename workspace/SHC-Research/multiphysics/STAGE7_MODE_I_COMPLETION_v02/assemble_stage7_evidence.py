"""Assemble actual 16/64 native results. No engineering application dispatch."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = Path('D:/SHC-Research-Backups/STAGE7_MODE_I_COMPLETION_v02')
REGISTRY_SHA = 'ce6951fa6debd727936a77cdff116b1b76745c411532f6796a4a3d47aaf7dea3'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, value):
    with path.open('x', encoding='utf8') as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write('\n')


def record(path):
    return {'path': path.as_posix(), 'bytes': path.stat().st_size, 'sha256': sha(path)}


def main():
    results = {n: read(HERE / f'G01_COMPOSITE{n}_NATIVE_READBACK.json') for n in (16, 64)}
    rows = []
    metrics = ['max_exact_parent_face_opening_m', 'max_native_gauss_opening_m',
               'native_max_normal_traction_Pa', 'native_paired_secant_cohesive_energy_J',
               'native_solid_energy_J', 'reconstructed_cavity_potential_J',
               'cavity_absolute_pressure_Pa_conditional']
    for a, b in zip(results[16]['states'], results[64]['states']):
        assert a['saved_set'] == b['saved_set']
        for metric in metrics:
            x, y = a[metric], b[metric]
            rows.append({'saved_set': a['saved_set'], 'support_separation_m': a['support_separation_m'],
                         'quantity': metric, 'composite16': x, 'composite64': y,
                         'relative_difference_over_64': abs(x-y)/abs(y) if y != 0 else None,
                         'absolute_difference': abs(x-y),
                         'interpretation': 'Different native sampling locations' if metric in
                            ('max_native_gauss_opening_m', 'native_max_normal_traction_Pa') else
                            'Matched physical quantity',
                         'evidence16': f'G01_COMPOSITE16_NATIVE_READBACK.json#/states/{a["saved_set"]-1}/{metric}',
                         'evidence64': f'G01_COMPOSITE64_NATIVE_READBACK.json#/states/{b["saved_set"]-1}/{metric}'})
    with (HERE / 'NATIVE_INTEGRATION_COMPARISON.csv').open('x', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    # Preserve the entire historical registry byte-for-byte, including failures.
    registry = ROOT / 'ACTUAL_CAPSULE_SHELL_FRACTURE/v01/20_validation/UPDATED_240_CASE_REGISTRY.csv'
    assert sha(registry) == REGISTRY_SHA
    with registry.open(encoding='utf-8-sig', newline='') as f:
        original_rows = list(csv.DictReader(f))
    assert len(original_rows) == 240
    copy = HERE / 'PRESERVED_240_CASE_REGISTRY.csv'
    shutil.copyfile(registry, copy); assert sha(copy) == REGISTRY_SHA
    matched = [r for r in rows if r['saved_set'] > 1 and r['interpretation'] == 'Matched physical quantity']
    integration_check = all(r['relative_difference_over_64'] is not None and
                            r['relative_difference_over_64'] <= .05 for r in matched)
    native_checks = {str(n): results[n]['checks'] for n in results}
    vector_certificate = read(HERE/'WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json')
    admission = {
        'status': 'CONDITIONAL_NATIVE_NUMERICAL_COMPARISON_PHYSICAL_STAGE7_OPEN',
        'Gate_6A_original': 'REJECTED', 'stationary_Mode_I_10nm': 'RETAINED_EXISTING_SCOPE',
        'physical_Stage7_admitted': False, 'physical_PMMA_rupture_admitted': False,
        'production_hydraulic_or_Fluent_admitted': False,
        'same_parent_trace_integration_5pct_screen': integration_check,
        'native_checks': native_checks,
        'conditional_no_initiation_at_saved_states': vector_certificate['all_saved_parent_fields_certified'] and all(
            r['checks']['whole_parent_field_below_onset'] and r['checks']['native_no_damage_at_saved_states']
            for r in results.values()),
        'scope': 'Existing G01 epoxy-PMMA solids, conditional cohesive law and sealed gas-liquid cavity, 0 to50nm at five saved states.',
        'structural_mesh_convergence': 'Not established by changing integration alone.',
        'native_mechanical_time_interpretation': 'Static load parameter; no physical strain-rate qualification.',
        'half_stiffness_specimen_sensitivity': 'PREPARED_NOT_EXECUTED',
        'orientation_independent_whole_face_certificate': record(HERE/'WHOLE_FACE_VECTOR_GAP_CERTIFICATE.json'),
        'unsaved_states': 'No stronger all-state damage claim than the native saved history supports.',
        'physical_missing': ['Target epoxy formulation, cure and matched fracture calibration',
                             'Thin PMMA shell failure and curved epoxy-PMMA interface calibration',
                             'Target cavity filling fraction, initial absolute pressure and gas/cavitation response',
                             'Qualified propagation with resolved process zone and validated path'],
        'candidate_count': 240, 'registry_sha256': REGISTRY_SHA,
        'evidence': [record(HERE / f'G01_COMPOSITE{n}_NATIVE_READBACK.json') for n in results],
    }
    save(HERE / 'STAGE7_ADMISSION.json', admission)
    prior = ROOT / 'multiphysics/RESEARCH_COMPLETION_20261129/FOURTEEN_STAGE_STATUS.json'
    status = read(prior)
    status['source_status_preserved'] = record(prior)
    status['scope'] = admission['scope']
    status['stages']['7'] = {'status': admission['status'], 'evidence':
                           ['STAGE7_ADMISSION.json', 'NATIVE_INTEGRATION_COMPARISON.csv']}
    status['production_Fluent_admitted'] = False
    status['new_native_G01_integration_levels'] = [16,64]
    status['physical_Stage7_admitted'] = False
    save(HERE / 'FOURTEEN_STAGE_STATUS.json', status)
    with (HERE / 'FOURTEEN_STAGE_STATUS.csv').open('x', encoding='utf8', newline='') as f:
        writer = csv.writer(f); writer.writerow(['stage','scientific_status','evidence'])
        for key, value in status['stages'].items():
            writer.writerow([key, value['status'], json.dumps(value['evidence'])])
    native_files = []
    costs = []
    for n in results:
        folder = NATIVE / f'G01_COMPOSITE{n}'
        project = f'G01_Composite{n}_Equilibrium'
        required = [folder/(project+'.wbpj'), folder/(project+'.wbpz'),
                    folder/f'{project}_files/dp0/SYS-1/MECH/file.rst',
                    folder/f'{project}_files/dp0/SYS-1/MECH/solve.out',
                    folder/f'{project}_files/dp0/SYS-1/MECH/ds.dat']
        for path in required:
            assert path.is_file(); native_files.append(record(path))
        monitor=required[2].with_name('file.mntr')
        completed=[line.split() for line in monitor.read_text(errors='replace').splitlines()
                   if re.match(r'^\s*\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+',line)]
        assert len(completed)==5
        costs.append({'children':n,'native_completed_saved_states':len(completed),
                      'cumulative_equilibrium_iterations':int(completed[-1][4]),
                      'native_monitor_elapsed_s':float(completed[-1][7]),
                      'native_monitor_memory_GB':float(completed[-1][8]),
                      'source':record(monitor)})
        with zipfile.ZipFile(folder/(project+'.wbpz')) as z:
            assert z.testzip() is None
        for path in folder.glob('G01_COHESIVE_*.png'):
            target = HERE/'native_contours'/f'composite{n}_{path.name}'
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(path,target); assert sha(path)==sha(target)
    save(HERE/'NATIVE_EXECUTION_MANIFEST.json', {'files':native_files,'native_monitors':costs,
         'large_files_in_portable_package':False, 'historical_native_files_overwritten':False})
    plot(results)
    print(json.dumps({'admission':admission,'comparison_rows':len(rows)},indent=2))


def plot(results):
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,3,figsize=(13.8,4.3),layout='constrained')
    for n, data in results.items():
        states = data['states']; x = [s['support_separation_m']*1e9 for s in states]
        axes[0].plot(x,[s['max_exact_parent_face_opening_m']*1e12 for s in states],'o-',label=f'{n} children')
        axes[1].plot(x,[s['native_paired_secant_cohesive_energy_J'] for s in states],'o-',label=f'{n} children')
        axes[2].plot(x,[s['cavity_absolute_pressure_Pa_conditional']/1000 for s in states],'o-',label=f'{n} children')
    axes[0].axhline(results[16]['frozen_onset_opening_m']*1e12,color='#a04444',linestyle='--',label='Conditional onset')
    for ax, label in zip(axes,['Cohesive parent peak opening (pm)','Paired cohesive energy (J)','Conditional absolute cavity pressure (kPa)']):
        ax.set_xlabel('Prescribed support separation (nm)'); ax.set_ylabel(label)
        ax.grid(alpha=.2); ax.legend(fontsize=8)
    fig.suptitle('Native G01 integration comparison on the same structural mesh')
    fig.savefig(HERE/'G01_NATIVE_INTEGRATION_COMPARISON.png',dpi=200)
    plt.close(fig)
    points=np.genfromtxt(HERE/'G01_COMPOSITE64_TERMINAL_POINTS.csv',delimiter=',',names=True)
    fig,axes=plt.subplots(1,2,figsize=(11,4.7),layout='constrained')
    for ax,key,label,scale in [(axes[0],'normal_traction_Pa','Native normal traction (MPa)',1e-6),
                               (axes[1],'normal_opening_m','Native normal separation (pm)',1e12)]:
        scatter=ax.scatter(points['reference_x_m']*1e6,points['reference_z_m']*1e6,
                           c=points[key]*scale,s=2,rasterized=True,cmap='viridis')
        fig.colorbar(scatter,ax=ax,label=label)
        ax.set_xlabel('Reference x (um)');ax.set_ylabel('Reference z (um)');ax.set_aspect('equal')
    fig.suptitle('G01 cohesive band, 50 nm support separation: unsmoothed native Gauss points')
    fig.savefig(HERE/'G01_COMPOSITE64_NATIVE_GAUSS_FIELDS.png',dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    main()
