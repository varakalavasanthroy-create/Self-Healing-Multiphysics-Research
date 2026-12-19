from pathlib import Path
R=Path(__file__).resolve().parent;s=(R/'remaining_native_readback_20261116.py').read_text()
s=s.replace('/02_filling_gate/native_readback','/02_filling_gate/native_readback_v2')
start=s.index('   info=s.fields.field_info');end=s.index("   result['source_hashes_unchanged']",start)
s=s[:start]+'''   import numpy as np
   fd=s.fields.field_data
   result['surface_info']=fd.surfaces()
   result['scalar_fields']=fd.scalar_fields()
   result['field_data_signature']=str(inspect.signature(fd.get_field_data))
   zi=s.fields.solution_variable_info.get_zones_info();result['zones']={n:str(zi[n]) for n in zi.zone_names}
   for domain in ['mixture','phase-1','phase-2']:
    try:
     vi=s.fields.solution_variable_info.get_variables_info(zone_names=['interior'],domain_name=domain)
     result[domain+'_face_variables']=list(vi.solution_variables)
     arrays={}
     for vn in vi.solution_variables:
      if any(key in vn for key in ['FLUX','CENTROID','AREA','VOF']):
       try:
        arr=np.asarray(s.fields.solution_variable_data.get_data(variable_name=vn,zone_names=['interior'],domain_name=domain)['interior'])
        arrays[vn]=arr;result[domain+'_'+vn]={'shape':arr.shape,'min':float(arr.min()),'max':float(arr.max())}
       except Exception as e:result[domain+'_'+vn+'_error']=str(e)[:500]
     if arrays:np.savez_compressed(O/(domain+'_native_face_fields.npz'),**arrays)
    except Exception as e:result[domain+'_face_error']=str(e)[:700]
''' +s[end:]
(R/'remaining_native_readback_v2_20261116.py').write_text(s)
