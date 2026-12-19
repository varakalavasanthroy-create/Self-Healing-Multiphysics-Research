"""Separate controlled force-unit conversion suggested by native ANSYS warning.
All geometry/displacements in m, forces in MN instead of N. This does not
change the physical stiffness ratio or certify matrix conditioning.
"""
import re,shutil
from common import *
from native_driver import solve
src=HERE/'CORRECTED_NATIVE_CONTACT_ATTEMPTS/FTOL_absolute_0p5nm_A01'
out=src.parent/'FORCE_UNITS_MN_A02';out.mkdir(exist_ok=False)
deck=(src/'crack.inp').read_text()
def change(m):return m.group(1)+f'{float(m.group(2))*1e-6:.15e}'
deck,n=re.subn(r'(MP,EX,1,)([^\s]+)',change,deck);assert n==1
(out/'crack.inp').write_text(deck);shutil.copy2(src/'pairing.json',out/'pairing.json')
save(out/'input.json',dict(parent_sha256=sha(src/'crack.inp'),deck_sha256=sha(out/'crack.inp'),only_change='Force unit N -> MN: E numeric3.4e9 ->3400 MN/m2. Geometry,meter displacements,FTOLN,FKN,BCs unchanged.',force_unit_N=1e6,pressure_to_Pa=1e6,energy_to_J=1e6,raw_stress_header_caveat='Inherited labels _Pa in raw native stress export are overridden by this explicit MN/m2 schema; apply1e6 for SI. Raw contact pressure is MN/m2.',criteria_sha256=sha(HERE/'criteria.json')))
solve(out);print('Unit trial native solve complete; numerical invariance and all gates require assessment')
