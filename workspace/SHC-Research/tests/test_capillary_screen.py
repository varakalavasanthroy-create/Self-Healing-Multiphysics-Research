import math
import pytest
from shc.capillary_screen import screen

FIXTURE=dict(h_m=1e-5,x0_m=1e-4,mu_Pa_s=.004,gamma_N_m=.032,theta_rad=math.pi/3,rho_kg_m3=970.)

def test_slit_factor_of_two_and_angle_units():
    d=screen(**FIXTURE)
    # Independent exact cos60=1/2 and slit resistance gives pressure3200Pa.
    assert d['capillary_pressure_Pa']==pytest.approx(3200.)
    assert d['initial_ideal_speed_m_s']==pytest.approx(1/15)
    assert d['Re_h']==pytest.approx(97/600)
    assert d['Ca']==pytest.approx(1/120)
    with pytest.raises(ValueError):screen(**{**FIXTURE,'theta_rad':60.})

def test_physical_scaling():
    d=screen(**FIXTURE);double=screen(**{**FIXTURE,'mu_Pa_s':.008})
    assert double['initial_ideal_speed_m_s']==pytest.approx(d['initial_ideal_speed_m_s']/2)
    assert double['Re_h']==pytest.approx(d['Re_h']/4)
    assert double['Ca']==pytest.approx(d['Ca'])

@pytest.mark.parametrize('bad',[0.,-1.,float('nan'),float('inf'),True])
def test_invalid_viscosity_rejected(bad):
    with pytest.raises(ValueError):screen(**{**FIXTURE,'mu_Pa_s':bad})
