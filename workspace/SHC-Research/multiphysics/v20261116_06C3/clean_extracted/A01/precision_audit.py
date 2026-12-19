"""Read-only audit of ENF precision differences between Stage6C2 and6C3."""
import numpy as np
from ansys.mapdl import reader
from common import *
def main():
 rows=[]
 for m in load(HERE/'NATIVE_EXPORT_MANIFEST.json'):
  r=reader.read_binary(m['native_RST']);ids,v,_=r.element_solution_data(r.nsets-1,'ENF');d=dict(zip(map(int,ids),v));data=load(HERE/m['path']);old=new=0.;types=set()
  for f in data['faces']:
   a=np.asarray(d[f['element']][:12]);types.add(str(a.dtype));old+=float(-(a.reshape(4,3)*1e6)[:,1].sum());new+=float(-(a.astype(float).reshape(4,3)*1e6)[:,1].sum())
  rows.append(dict(case=m['name'],native_reader_dtype=sorted(types),C2_style_scale_and_element_sum_before_float64_N=old,C3_float64_before_scale_and_sum_N=new,difference_N=new-old,source_RST_sha256=m['native_RST_sha256'],physics_changed=False))
 save(HERE/'ENF_PRECISION_AUDIT.json',rows);print(rows)
if __name__=='__main__':main()
