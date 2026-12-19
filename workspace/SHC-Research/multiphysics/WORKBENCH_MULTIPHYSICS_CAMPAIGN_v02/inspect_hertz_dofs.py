from pathlib import Path
from ansys.mapdl import reader
import numpy as np
h=Path(__file__).resolve().parent
for p in (h/"Stage6_Workbench_V02_files/dp0/SYS-1/MECH/file.rst",
          h.parent/"v20261118_06C6/NATIVE/HERTZ_AL_N08/case.rst"):
    r=reader.read_binary(p)
    n,u=r.nodal_solution(r.nsets-1)
    print(p, r.result_dof(r.nsets-1),u.shape)
    by=dict(zip(n,u))
    for k in (273,274,275,1580,1576):
        print(k,by[k])
    v,i,d=r.nodal_reaction_forces(r.nsets-1)
    print("Pilot",[(int(b),float(a)) for a,b in zip(v[i==1580],d[i==1580])])
