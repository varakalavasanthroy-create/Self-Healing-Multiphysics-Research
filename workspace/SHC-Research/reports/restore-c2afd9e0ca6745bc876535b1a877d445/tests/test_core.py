import math, sqlite3
import pytest
from shc.core import ElasticCase,CapsuleGeometry,register,validate_displacement

def example(**updates):
    args=dict(label='test',length_mm=10,area_mm2=1,modulus_mpa=1000,force_n=1,elements=10,source='Synthetic constants')
    args.update(updates); return ElasticCase(**args)

def test_units():
    # N/(mm^2 * MPa) is dimensionless since 1 MPa = 1 N/mm^2.
    assert example().expected()==pytest.approx(.01)

@pytest.mark.parametrize('updates',[{'length_mm':-1},{'modulus_mpa':math.nan},{'elements':2.5},{'label':'../escape'},{'command':'whoami'}])
def test_reject_invalid(updates):
    with pytest.raises(ValueError): example(**updates)

def test_geometry_partition():
    g=CapsuleGeometry(matrix_mm=(2,2,2),diameter_mm=1,shell_mm=.1)
    assert sum(g.volumes().values())==pytest.approx(8)
    assert all(x>0 for x in g.volumes().values())

def test_impossible_shell():
    with pytest.raises(ValueError): CapsuleGeometry(matrix_mm=(2,2,2),diameter_mm=1,shell_mm=.6)

def test_registry_restart(tmp_path):
    db=tmp_path/'registry.sqlite'; first=register(example(),db)
    assert register(example(),db)==first
    with sqlite3.connect(db) as c: assert c.execute('SELECT count(*) FROM cases').fetchone()[0]==1

def test_bad_solver_output():
    with pytest.raises(ValueError): validate_displacement(.1,example())
    with pytest.raises(ValueError): validate_displacement(math.nan,example())
