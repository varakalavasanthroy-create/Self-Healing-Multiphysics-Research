"""Cross-check key MATLAB results independently with Decimal arithmetic."""
import csv
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V04 = HERE.parent / 'WORKBENCH_MULTIPHYSICS_CAMPAIGN_v04'


def read_decimal_json(path):
    return json.loads(path.read_text(encoding='utf-8'), parse_float=Decimal)


def verify(actual, expected, relative_tolerance='1e-9'):
    assert abs(actual - expected) <= Decimal(relative_tolerance) * max(abs(actual), abs(expected))


def main():
    result = HERE / 'MATLAB_V05_RESULTS.json'
    receipt = read_decimal_json(HERE / 'MATLAB_V05_MCP_02.json')
    assert not receipt['response']['isError'] and receipt['inputs_unchanged']
    assert hashlib.sha256(result.read_bytes()).hexdigest() == receipt['result_sha256']
    for rel, original in receipt['input_sha256'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == original

    matlab = read_decimal_json(result)
    assert matlab['numerical_assertions'] == 'PASS'
    matched = read_decimal_json(V04 / 'G01_NATIVE_AREA_CROSSCHECK.json')['cases']
    less, more = matched
    assert (less['label'], more['label']) == ('less', 'more')
    area = more['one_face_crack_area_m2'] - less['one_face_crack_area_m2']
    solid = (less['native_solid_energy_J'] - more['native_solid_energy_J']) / area
    core = (less['core_elastic_energy_J'] - more['core_elastic_energy_J']) / area
    force_work = (less['reaction_half_work_J'] - more['reaction_half_work_J']) / area
    check = matlab['G01_energy_partition']
    verify(check['delta_crack_area_m2'], area)
    verify(check['solid_G_J_m2'], solid)
    verify(check['core_G_J_m2'], core)
    verify(check['total_G_J_m2'], solid+core)
    verify(check['reaction_half_work_G_J_m2'], force_work)

    force_old = Decimal(0)
    displacement_old = Decimal(0)
    total_work = Decimal(0)
    with (V04 / 'MECH_NATIVE_LOAD_PATH_SOLID_NODES.csv').open(encoding='utf-8', newline='') as stream:
        history = list(csv.DictReader(stream))
    for i, row in enumerate(history):
        displacement = Decimal(row['maximum_displacement_m'])
        force = Decimal(row['top_axial_reaction_N']) - Decimal(row['bottom_axial_reaction_N'])
        total_work += (displacement - displacement_old) * (force_old+force) / 2
        verify(matlab['G01_load_path']['segmented_reaction_work_J'][i], total_work)
        force_old, displacement_old = force, displacement

    static = read_decimal_json(V04 / 'A03_STATIC_INTERFACE_02/EXECUTION.json')
    radius = static['initial']['liquid_equivalent_radius_m']
    verify(matlab['planar_static_capillary_check']['jump_from_liquid_area_equivalent_radius_Pa'],
           Decimal('0.032') / radius)
    verify(matlab['planar_static_capillary_check']['circle_radius_inferred_from_native_terminal_jump_m'],
           Decimal('0.032') / static['terminal']['pressure_jump_Pa'])

    resistance = (Decimal('550000') ** 2) * (1 - Decimal('.35') ** 2) / Decimal('3.4e9')
    print('PASS | MATLAB receipt and five pinned files, energy partition, four work values and two static capillary checks')
    print(f'Historical conditional plane-strain fixture only: G_Ic = {resistance:.18g} J/m^2')


if __name__ == '__main__':
    with localcontext() as context:
        context.prec = 35
        main()
