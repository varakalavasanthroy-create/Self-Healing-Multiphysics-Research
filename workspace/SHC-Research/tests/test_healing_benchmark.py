import math
import numpy as np
import pytest
from shc.healing_benchmark import penetration,rectangular_mesh,interface_metrics,reserve_run

def test_washburn_limit():
    t=np.array([0,1e-6,1e-4]);x=penetration(t)
    np.testing.assert_allclose(x*x,1e-8+1e-5*.032*.5*t/(3*.004),rtol=2e-15)
def test_gas_resistance():
    t=np.array([0,1e-4]);g=1.7894e-5;x=penetration(t,gas_mu=g)
    recovered=6/(1e-5*.032*.5)*(.5*(.004-g)*(x*x-1e-8)+g*4e-4*(x-1e-4))
    np.testing.assert_allclose(recovered,t,atol=1e-18,rtol=3e-14)
    assert x[-1]<penetration(t)[-1]
def test_equal_viscosity():
    x=penetration(1e-4,gas_mu=.004)
    assert math.isclose(x,1e-4+1e-5*.032*.5*1e-4/(6*.004*4e-4))
@pytest.mark.parametrize('kw',[{'t':-1},{'t':float('nan')},{'t':1e-4,'theta':math.pi},{'t':1e-4,'gas_mu':-.1},{'t':1e-4,'h':0},{'t':1e-4,'x0':1}])
def test_invalid(kw):
    with pytest.raises(ValueError):penetration(**kw)
@pytest.mark.parametrize('nx,ny',[(200,4),(400,8),(800,16)])
def test_mesh(tmp_path,nx,ny):
    m=rectangular_mesh(tmp_path/'s.msh',nx,ny)
    assert math.isclose(m['cell_area_m2']*m['cells'],4e-9)
    assert (tmp_path/'s.msh').stat().st_size>1000

def test_interface_partition_order_and_multiple_fronts():
    cfg=dict(nx=4,ny=2,L_m=4.,h_m=2.,cells=8)
    xyz=np.array([[i+.5,j+.5] for j in range(2) for i in range(4)])
    alpha=np.array([1,1,0,0]*2,dtype=float);perm=[7,0,4,2,6,1,3,5]
    m=interface_metrics(xyz[perm],alpha[perm],cfg)
    assert m['central_front_m']==2.
    fragmented=interface_metrics(xyz,np.array([1,0,1,0]*2,dtype=float),cfg)
    assert fragmented['central_front_m'] is None and fragmented['crossing_count']==3
    with pytest.raises(ValueError):interface_metrics(np.zeros_like(xyz),alpha,cfg)

def test_duplicate_reservation_preserves_job(tmp_path):
    (tmp_path/'logs').mkdir();(tmp_path/'fluent').mkdir()
    file=reserve_run(tmp_path,['case_01'],'first-confirmed-prefect-id');original=file.read_bytes()
    with pytest.raises(FileExistsError):reserve_run(tmp_path,['case_01'],'retry-id')
    assert file.read_bytes()==original
    for name in ['../outside','..\\outside','C:/outside','x'*51,'Capsule']:
        with pytest.raises(ValueError):reserve_run(tmp_path,[name],'bad')
    (tmp_path/'fluent/case_02').mkdir()
    with pytest.raises(FileExistsError):reserve_run(tmp_path,['case_02'],'duplicate-native')
