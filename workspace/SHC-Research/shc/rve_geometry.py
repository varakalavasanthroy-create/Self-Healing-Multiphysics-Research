"""Versioned SI geometry/audit relations, independent of historical kernels.

Vf means outer capsule volume / cubic-cell volume, including shell and core.
This geometrical idealization supplies no strength, activation or healing law.
"""
import math
from pydantic import BaseModel,ConfigDict,Field,model_validator

LENGTH_FACTORS={'m':1.0,'mm':1e-3,'um':1e-6,'µm':1e-6}


def metres(value,unit):
    if type(value) not in (int,float) or not math.isfinite(value) or value<=0:
        raise ValueError('Positive finite explicit length required')
    if unit not in LENGTH_FACTORS:raise ValueError('Unsupported length unit')
    result=value*LENGTH_FACTORS[unit]
    if not math.isfinite(result) or result<=0:raise ValueError('Length conversion overflow/underflow')
    return result


class CubicCapsule(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False,strict=True)
    diameter_m:float=Field(gt=0)
    shell_thickness_m:float=Field(gt=0)
    capsule_volume_fraction:float=Field(gt=0,lt=math.pi/6)

    @model_validator(mode='after')
    def positive_core(self):
        if 2*self.shell_thickness_m>=self.diameter_m:raise ValueError('Shell consumes the core')
        if not math.isfinite(self.diameter_m**3) or self.diameter_m**3==0:
            raise ValueError('Unrepresentable volume scale')
        return self

    def calculate(self):
        d=self.diameter_m;t=self.shell_thickness_m;r=d/2;ri=r-t
        outer=math.pi*d**3/6
        core=4*math.pi*ri**3/3
        # Stable thin-shell volume avoids subtracting almost equal cubic volumes.
        shell=(4*math.pi/3)*t*(3*r*r-3*r*t+t*t)
        side=d*math.cbrt(math.pi/(6*self.capsule_volume_fraction))
        cell=side**3;matrix=cell-outer
        values={'outer_radius_m':r,'inner_radius_m':ri,'cell_side_m':side,
            'capsule_volume_m3':outer,'core_volume_m3':core,'shell_volume_m3':shell,
            'cell_volume_m3':cell,'matrix_volume_m3':matrix,
            'recovered_capsule_volume_fraction':outer/cell,'core_fraction_of_capsule':(ri/r)**3,
            'core_fraction_of_cell':core/cell,'shell_fraction_of_cell':shell/cell,
            'matrix_fraction_of_cell':matrix/cell,'minimum_clearance_m':(side-d)/2,
            'shell_to_radius_ratio':t/r,'capsule_number_density_per_m3':1/cell}
        if any(not math.isfinite(x) or x<=0 for x in values.values()):raise ValueError('Nonpositive/nonfinite geometry')
        if not math.isclose(core+shell,outer,rel_tol=5e-14):raise ValueError('Capsule volume partition failed')
        if not math.isclose(outer/cell,self.capsule_volume_fraction,rel_tol=2e-14):raise ValueError('Cell fraction failed')
        return values


def ideal_supply_equivalent_aperture(geometry):
    """n*D*Vcore per unit random planar crack area, in metres.

    Only an ideal supply opportunity: all intersected capsules activate, release
    and connect without losses. Not coverage, filling or fracture recovery.
    """
    values=geometry.calculate()
    return geometry.capsule_volume_fraction*values['core_fraction_of_capsule']*geometry.diameter_m


def slit_washburn_coefficient(aperture_m,gamma_n_per_m,theta_rad,viscosity_pa_s):
    """L²/t = h*gamma*cos(theta)/(3*mu), SI m²/s; ideal unlimited supply.

    Fully developed Newtonian no-slip planar slit, constant aperture, negligible
    inertia/gravity, vented gas; not a finite-capsule release solution.
    """
    vals=(aperture_m,gamma_n_per_m,theta_rad,viscosity_pa_s)
    if any(type(v) not in (float,int) or not math.isfinite(v) for v in vals):raise ValueError('Finite SI inputs required')
    if min(aperture_m,gamma_n_per_m,viscosity_pa_s)<=0 or not 0<=theta_rad<math.pi/2:
        raise ValueError('Positive properties and spontaneously wetting angle required')
    return aperture_m*gamma_n_per_m*math.cos(theta_rad)/(3*viscosity_pa_s)
