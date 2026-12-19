"""Read-only actual-field diagnostics plus a separate ideal slit calculation.
No solver launch, parameter tuning, material approval or animation generation.
"""
import csv,datetime,hashlib,json,math,sys
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
from workflows.evidence_research import verify_baseline
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mean(a,w,m):return float(np.average(a[m],weights=w[m])) if m.any() else None
def main():
    out=BASE/'14_numerical_verification/entry_dynamics_20261115_01';out.mkdir(exist_ok=False)
    folder=BASE/'08_fluent_cases/CFD01_L0_A07';state=json.loads((folder/'execution.json').read_text())
    setup=json.loads((folder/'setup.json').read_text());history=json.loads((folder/'history.json').read_text())
    liquid=setup['materials']['fluid']['parameterized-healing-liquid']
    rho=liquid['density']['value'];mu=liquid['viscosity']['value']
    gamma=setup['models']['multiphase']['phase_interaction']['forces']['surface_tension'][0]['ppt_constant']
    theta=setup['boundary_conditions']['wall']['solid_wall']['phase']['mixture']['multiphase']['contact_angles']['phase-2-phase-1']['value']
    h=state['geometry']['aperture_m'];radius=state['geometry']['Ri_m'];outer=state['geometry']['Ro_m']
    assert rho>0 and mu>0 and gamma>0 and h>0 and 0<=theta<math.pi/2
    C=h*gamma*math.cos(theta)/(3*mu);tau=rho*h*h/(12*mu);rows=[]
    for r in history:
        p=BASE/r['npz'];assert sha(p)==r['npz_sha256']
        with np.load(p) as a:
            alpha=a['alpha'];xy=a['xyz'];weights=a['areas'];pressure=a['p'];speed=np.hypot(a['u'],a['v'])
            core=(xy**2).sum(axis=1)<radius**2;crack=xy[:,0]>=outer
            interface=(alpha>.01)&(alpha<.99);near_opening=(abs(xy[:,0]-outer)<10e-6)&(abs(xy[:,1])<10e-6)
            t=r['physical_time_s'];z=t/tau
            effective=tau*(z*z/2-z*z*z/6+z**4/24) if z<1e-4 else t+tau*math.expm1(-z)
            rows.append({'physical_time_s':t,'step':r['step'],
              'actual_crack_filling_fraction':r['crack_filling_fraction'],
              'actual_equivalent_crack_length_m':r['equivalent_crack_liquid_length_m'],
              'actual_cell_front_alpha05_m':r['x_front_alpha05_m'],
              'actual_core_liquid_mean_gauge_pressure_Pa':mean(pressure,weights,core&(alpha>=.9)),
              'actual_crack_gas_mean_gauge_pressure_Pa':mean(pressure,weights,crack&(alpha<=.1)),
              'actual_interface_peak_speed_m_s':float(speed[interface].max()) if interface.any() else None,
              'actual_opening_peak_speed_m_s':float(speed[near_opening].max()) if near_opening.any() else None,
              'ideal_infinite_slit_Lucas_Washburn_length_m':math.sqrt(C*t),
              'ideal_infinite_slit_inertial_length_m':math.sqrt(max(0,C*effective))})
    assert rows[0]['ideal_infinite_slit_inertial_length_m']==0
    assert all(v['ideal_infinite_slit_inertial_length_m']<=v['ideal_infinite_slit_Lucas_Washburn_length_m']+1e-15 for v in rows)
    assert math.isclose(C,1.3333333333333337e-5,rel_tol=1e-12)
    with (out/'ACTUAL_FIELDS_AND_SEPARATE_IDEAL_REFERENCE.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    result={'execution_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_case':'CFD01_L0_A07',
      'input_sha256':{n:sha(folder/n) for n in ['execution.json','setup.json','history.json']},
      'source_fields_hash_verified':len(rows),'rho_kg_m3':rho,'mu_Pa_s':mu,'gamma_N_m':gamma,
      'contact_angle_setting_SI_rad':theta,'aperture_m':h,'ideal_C_m2_s':C,'ideal_inertial_time_s':tau,
      'final_diagnostic':rows[-1],'status':'EXECUTED_READ_ONLY_DIAGNOSTIC_NOT_VALIDATION',
      'original_resolution_gate':'FAILED','root_cause':'NOT_IDENTIFIED',
      'mesh_time_convergence':'NOT_ESTABLISHED','target_material_properties_approved':False,
      'baseline_unchanged':verify_baseline()}
    (out/'RESULT.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    (out/'INTERPRETATION.md').write_text('''# Entry-dynamics diagnostic

Date2026-11-15. SourceCFD01_L0_A07; actual Fluent2026R1 fields read without a
solver launch. All31 saved NPZ source hashes were checked. Input values are read
from the native setup, not replaced with literature values.

CSV columns prefixed actual are calculated from the saved cell fields. Interface
speeds and bulk inventory advance describe different quantities. High localized
velocity does not demonstrate a large net volume entering the crack. Cell-area
weighted pressure means are diagnostics, not a face-flux conservation proof.

The two ideal columns are separate mathematical references, NOT simulated
capsule states. For an ideal infinite constant-aperture slit with a constant
reservoir pressure, negligible gas resistance and static wetting:
C=h*gamma*cos(theta)/(3*mu), [C]=m2/s; x_LW=sqrt(C*t).
Including ideal liquid inertia gives tau=rho*h2/(12*mu), [tau]=s, and
x2=C*(t-tau*(1-exp(-t/tau))) with x(0)=0 and initially zero momentum.
Small t/tau is evaluated by its series to avoid subtraction cancellation.
The implemented zero-time and inertial-upper-bound checks passed.

The actual finite-capsule/neck/gas-access problem is NOT this ideal slit. Its
deviation cannot alone identify a bug, establish validation, or justify changing
contact angle. Finite geometry, contact-line behaviour and discretization remain
candidate influences requiring native controlled studies. No root cause is
claimed, no parameter was tuned and the original4um screen remains FAILED.

PyFluent Settings APIs generally use SI units; their floating-point setting must
not be confused with a degrees-valued TUI input. The preserved pi/3 value is
consistent with the intended60degree SI interpretation, but a future native
state_with_units check should confirm this specific setting before any change.
Official documentation:
https://fluent.docs.pyansys.com/version/stable/user_guide/units.html
https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_sec_multiphase_setup.html

Rupture strength, catalyst kinetics and healed-region properties cannot be
identified from these hydrodynamic fields. No rupture/cure/recovery prediction
was executed or approved by this diagnostic.
''',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
