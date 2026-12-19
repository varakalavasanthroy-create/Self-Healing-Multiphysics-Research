import math,json
import pytest
from shc.finite_capsule_mesh import generate
@pytest.mark.parametrize('dx',[2e-6,1e-6,.5e-6])
def test_finite_inventory_topology_and_units(tmp_path,dx):
    d=generate(tmp_path/'finite.msh',dx)
    assert d['connected_components']==1 and d['no_liquid_reservoir_inlet']
    assert d['initial_liquid_cell_count']<d['cells']
    assert d['boundary_face_counts']['gas_vent']>0 and d['boundary_face_counts']['crack_exit']>0
    assert d['core_area_relative_error']<2*dx/d['Ri_m']
    assert math.isclose(math.pi*d['Ri_m']**2*d['equivalent_fixed_depth_m'],d['spherical_core_volume_m3'],rel_tol=1e-14)
    assert math.isclose(d['Ro_m']-d['Ri_m'],d['t_m'],rel_tol=1e-14)
    assert d['initial_discrete_core_volume_m3']>0
    assert d['classification'].startswith('PREPARED_NOT_SOLVED') and not d['structural_rupture_validated']
    assert json.loads(json.dumps(d))['cells']==d['cells']
    with pytest.raises(FileExistsError):generate(tmp_path/'finite.msh',dx)
def test_reject_unreviewed_grid(tmp_path):
    with pytest.raises(ValueError):generate(tmp_path/'bad.msh',3e-6)
    assert not (tmp_path/'bad.msh').exists()
