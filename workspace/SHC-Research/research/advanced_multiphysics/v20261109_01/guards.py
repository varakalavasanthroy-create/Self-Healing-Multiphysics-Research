"""Fail-closed numerical readback guards. SI; no material-law changes."""
import math, re,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from shc.native_step_guard import validate_step
def energy(K,E,nu,state='plane_strain'):
    a=np.asarray(K,dtype=float)
    if a.shape!=(3,) or not np.isfinite(a).all() or not math.isfinite(E) or E<=0 or not -1<nu<.5 or state not in ('plane_strain','plane_stress'):raise ValueError('Invalid isotropic LEFM inputs')
    ep=E/(1-nu*nu) if state=='plane_strain' else E
    mu=E/(2*(1+nu))
    return float((a[0]**2+a[1]**2)/ep+a[2]**2/(2*mu))
def geometry(D,t,vf):
    if not all(math.isfinite(v) for v in (D,t,vf)) or D<=0 or not 0<2*t<D or not 0<vf<math.pi/6:raise ValueError('Invalid SI sphere/cube geometry; single sphere must fit without boundary contact')
    outer=math.pi*D**3/6;core=math.pi*(D-2*t)**3/6;L=(outer/vf)**(1/3)
    return {'L_m':L,'outer_m3':outer,'core_m3':core,'shell_m3':outer-core,'core_fraction':core/outer,'actual_vf':outer/L**3}
