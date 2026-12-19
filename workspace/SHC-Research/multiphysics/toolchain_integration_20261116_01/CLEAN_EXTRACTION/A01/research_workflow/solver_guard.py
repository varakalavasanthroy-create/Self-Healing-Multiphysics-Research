"""Heavy-worker preflight only. No subprocess dispatch in this increment."""
from pathlib import Path
import json
from SCIENTIFIC_GATE_ENGINE.engine import downstream,sha
BASE=Path(__file__).resolve().parents[1]
TEMPLATES={'MATLAB_ANALYTICAL_TESTS','MAPDL_HOMOGENEOUS_CONTACT','FLUENT_CAPSULE_RELEASE'}
def prepare(template,stage,case_id,gate6,production=False):
    if template not in TEMPLATES:raise ValueError('No arbitrary process/command template')
    return dict(template=template,stage=stage,case_id=case_id,production=production,dispatch_enabled=False,will_launch=False,
        scientific_admission=downstream(stage,case_id,gate6) if stage>=7 else {'outcome':'CONDITIONAL','reason':'Separate solver approval, license and resources required'},
        required_guard='Existing logs/heavy-solver.lock byte-range lock; no existing MATLAB/ANSYS/Fluent; >=8GB free RAM; native2CPU/1024MB; no process termination',
        current_scope='DRY_RUN_ONLY; global MCP/configuration unchanged')
def dispatch(plan):
    raise PermissionError('Production/solver dispatch disabled for toolchain integration; dry-run plans only')
