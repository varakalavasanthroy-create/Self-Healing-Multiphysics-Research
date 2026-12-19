"""SI-only ideal planar-slit screening; not a CFD or material calibration."""
import math
from numbers import Real

def screen(*,h_m,x0_m,mu_Pa_s,gamma_N_m,theta_rad,rho_kg_m3):
    values=locals().copy()
    for name,value in values.items():
        if isinstance(value,bool) or not isinstance(value,Real) or not math.isfinite(value):raise ValueError('Finite real SI input required: '+name)
        if name!='theta_rad' and value<=0:raise ValueError('Positive SI input required: '+name)
    if not 0<=theta_rad<math.pi/2:raise ValueError('Spontaneous-wetting fixture requires 0 <= theta_rad < pi/2')
    # Fully developed, negligible gas resistance/inertia. x^2=x0^2+C*t.
    coefficient=h_m*gamma_N_m*math.cos(theta_rad)/(3*mu_Pa_s)
    velocity=coefficient/(2*x0_m)
    result={'capillary_pressure_Pa':2*gamma_N_m*math.cos(theta_rad)/h_m,
            'squared_front_coefficient_m2_s':coefficient,'initial_ideal_speed_m_s':velocity,
            'Re_h':rho_kg_m3*velocity*h_m/mu_Pa_s,'Ca':mu_Pa_s*velocity/gamma_N_m}
    if any(not math.isfinite(x) for x in result.values()):raise ValueError('Screening overflow; input scales unsupported')
    return result
