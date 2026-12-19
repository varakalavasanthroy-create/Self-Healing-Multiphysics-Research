"""Fail-closed admission of a computed, connected hydraulic aperture field.

This validates a transfer contract, not an interpolation algorithm or CFD mesh.
JSON units must be SI; each face has paired surface coordinates and area.
"""
import hashlib,json,math
from pathlib import Path
def validate(m,root):
 required={'case_id','source_file','source_sha256','mechanical_verified','units','frame','normal','lower_m','upper_m','face_area_m2','fluid_volume_m3','connectivity_verified','topology_change_supported'}
 if not required<=m.keys():raise ValueError('Missing transfer fields')
 if not m['mechanical_verified'] or not m['connectivity_verified'] or not m['topology_change_supported']:raise ValueError('Unverified mechanics, connectivity or rupture topology')
 if m['units']!='SI' or m['frame']!='GLOBAL_CARTESIAN':raise ValueError('Units/frame mismatch')
 root=Path(root).resolve();p=(root/m['source_file']).resolve()
 if not p.is_relative_to(root):raise ValueError('Source outside approved root')
 if hashlib.sha256(p.read_bytes()).hexdigest()!=m['source_sha256']:raise ValueError('Source checksum mismatch')
 n=m['normal']
 if len(n)!=3 or any(not math.isfinite(x) for x in n) or abs(sum(x*x for x in n)-1)>1e-10:raise ValueError('Invalid unit normal')
 lo=m['lower_m'];hi=m['upper_m'];areas=m['face_area_m2']
 if not len(lo)==len(hi)==len(areas) or not areas:raise ValueError('Surface correspondence missing')
 gaps=[]
 for a,b,A in zip(lo,hi,areas):
  if len(a)!=3 or len(b)!=3 or not all(math.isfinite(x) for x in a+b+[A]) or A<=0:raise ValueError('Invalid face')
  gap=sum((y-x)*z for x,y,z in zip(a,b,n))
  if gap<=0:raise ValueError('Closed/penetrating face: split connectivity before admission')
  gaps.append(gap)
 vol=sum(a*h for a,h in zip(areas,gaps));target=m['fluid_volume_m3']
 if not math.isfinite(target) or target<=0 or abs(vol/target-1)>1e-3:raise ValueError('Volume mapping discrepancy >0.1%')
 return {'case_id':m['case_id'],'gap_m':gaps,'mapped_volume_m3':vol,'status':'CONTRACT_CHECK_PASSED_NOT_CFD_VERIFIED'}
