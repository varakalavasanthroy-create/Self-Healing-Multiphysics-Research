from common import *
from analyze_native import model
def main():
 name='ORIGINAL_CYLINDER_PURE_LM';m=model(name);bc={(n,a) for n,a,v in m['bc']};native=load(HERE/'OPERATOR_RESULTS'/name/'MULTIPLIER_COORDINATES.json');present={r['lower_physical_node']:r for r in native};data=load(HERE/'baseline/Stage6C4/NATIVE_CONTACT_ATTEMPTS'/name/'ORIGINAL_DIAGNOSTIC_RESULT.json');press={};pairs={}
 for f in data['native_fields']:
  for a,b,p in zip(f['lower'],f['upper'],f['native_pressure_Pa']):pairs[a]=b;press.setdefault(a,[]).append(p)
 rows=[]
 for lo,hi in sorted(pairs.items()):
  r=present.get(lo);rows.append(dict(lower_node=lo,upper_node=hi,x_m=m['nodes'][lo][0],z_m=m['nodes'][lo][2],shared_node=lo==hi,both_normal_D=(lo,1) in bc and (hi,1) in bc,native_active_multiplier=r is not None,multiplier_equation=r['matrix_equation'] if r else None,native_reported_pressure_min_Pa=min(press[lo]),native_reported_pressure_max_Pa=max(press[lo]),native_internal_node=r['internal_node'] if r else None,evidence='Native HBMAT equation map/couplings + prior native nodal pressure records'))
 csvout(HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.csv',rows)
 absent=[r for r in rows if not r['native_active_multiplier']];mx=max(r['native_reported_pressure_max_Pa'] for r in absent);ref=data['conditional_affine_reference_Pa']
 save(HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json',dict(pairs=len(rows),native_active=sum(r['native_active_multiplier'] for r in rows),no_active_native_row=len(absent),shared=sum(r['shared_node'] for r in rows),both_normal_D=sum(r['both_normal_D'] for r in rows),shared_and_both_D=sum(r['shared_node'] and r['both_normal_D'] for r in rows),missing_rows_coincide_with_shared_or_prescribed=all(r['native_active_multiplier']!=(r['shared_node'] or r['both_normal_D']) for r in rows),missing_rows_all_report_zero_pressure=all(r['native_reported_pressure_min_Pa']==0 and r['native_reported_pressure_max_Pa']==0 for r in absent),missing_rows_exactly_zero_count=sum(r['native_reported_pressure_max_Pa']==0 for r in absent),missing_rows_nonzero_count=sum(r['native_reported_pressure_max_Pa']!=0 for r in absent),missing_rows_max_native_pressure_Pa=mx,reference_pressure_Pa=ref,missing_rows_max_pressure_reference_ratio=mx/ref,Gate6A='REJECTED',reason='Five shared-front locations report exactly0; nineteen prescribed locations retain tiny nonzero pressure. No clipping to0 or per-node penalty-fallback claim. Retained active multipliers and full-patch output are different observables.'))
 print(json.dumps(load(HERE/'ORIGINAL_NATIVE_INTERFACE_CLASSIFICATION.json')))
if __name__=='__main__':main()
