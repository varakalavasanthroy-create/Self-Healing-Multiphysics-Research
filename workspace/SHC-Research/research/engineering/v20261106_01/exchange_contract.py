"""Validate one-way engineering evidence. Never execute transferred content."""
from __future__ import annotations
import hashlib
import math
from pathlib import Path
import uuid

CLASSIFICATIONS={'MEASURED','LITERATURE_DERIVED','CONDITIONAL_ASSUMED','SYNTHETIC','NOT_IDENTIFIABLE'}
STAGES={'ANALYTICAL','STRUCTURAL','CFD','CHEMISTRY','RECOVERY'}

def validate(manifest,root,*,require_target_cfd=False):
    """Reject non-SI, malformed coordinates, altered files and false CFD gates."""
    if not isinstance(manifest,dict):raise ValueError('Manifest must be an object')
    allowed={'schema_version','case_id','stage','classification','units','coordinate_rotation','time_s','files',
             'structural_verified','geometry_role','formulation_id','initial_supply_m3','calibration_dataset_ids','validation_dataset_ids'}
    if set(manifest)-allowed:raise ValueError('Unexpected fields')
    if manifest.get('schema_version')!=1:raise ValueError('Unsupported schema')
    case=uuid.UUID(manifest['case_id'])
    if str(case)!=manifest['case_id']:raise ValueError('Canonical UUID required')
    if manifest['stage'] not in STAGES or manifest['classification'] not in CLASSIFICATIONS:raise ValueError('Unrecognized evidence status')
    if manifest['units']!={'length':'m','stress':'Pa','time':'s','volume':'m3','energy_release':'J/m2'}:raise ValueError('Exact SI units required')
    R=manifest['coordinate_rotation']
    if len(R)!=3 or any(len(row)!=3 for row in R):raise ValueError('3x3 rotation required')
    if any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) for row in R for x in row):raise ValueError('Finite rotation required')
    for i in range(3):
        for j in range(3):
            if abs(sum(R[k][i]*R[k][j] for k in range(3))-(i==j))>1e-10:raise ValueError('Rotation must be orthonormal')
    det=sum(R[0][i]*(R[1][(i+1)%3]*R[2][(i+2)%3]-R[1][(i+2)%3]*R[2][(i+1)%3]) for i in range(3))
    if abs(det-1)>1e-10:raise ValueError('Right-handed coordinates required')
    times=manifest['time_s']
    if not times or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0 for x in times):raise ValueError('Nonnegative finite time required')
    if any(b<=a for a,b in zip(times,times[1:])):raise ValueError('Strictly increasing times required')
    if set(manifest.get('calibration_dataset_ids',[])) & set(manifest.get('validation_dataset_ids',[])):raise ValueError('Validation dataset overlaps calibration')
    root=Path(root).resolve()
    files=manifest['files']
    if not files:raise ValueError('No numerical artifacts supplied')
    seen=set()
    for item in files:
        if set(item)!={'path','sha256'}:raise ValueError('Unexpected artifact keys')
        name=item['path']
        if not isinstance(name,str) or ':' in name or '\\' in name:raise ValueError('Portable relative paths required')
        path=(root/name).resolve()
        if path==root or root not in path.parents or path.suffix.lower() not in {'.csv','.json'}:raise ValueError('Only confined numerical data allowed')
        if name in seen:raise ValueError('Duplicate artifact')
        seen.add(name)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:raise ValueError('Checksum mismatch')
    if require_target_cfd:
        if manifest['stage']!='STRUCTURAL' or manifest.get('structural_verified') is not True:raise ValueError('Verified structural prerequisite missing')
        if manifest.get('geometry_role')!='CRACK_CAPSULE_RELEASE_GEOMETRY':raise ValueError('Intact or capsule-free benchmark cannot supply rupture geometry')
        if not manifest.get('formulation_id') or manifest['classification'] in {'SYNTHETIC','NOT_IDENTIFIABLE'}:raise ValueError('Target formulation evidence missing')
        V=manifest.get('initial_supply_m3')
        if isinstance(V,bool) or not isinstance(V,(int,float)) or not math.isfinite(V) or V<=0:raise ValueError('Finite positive capsule supply required')
    return {'case_id':str(case),'status':'MANIFEST_VERIFIED','coupling':'ONE_WAY_DATA_EXCHANGE','physical_validation':'NOT_INFERRED'}
