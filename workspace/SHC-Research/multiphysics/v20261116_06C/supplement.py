"""Additional read-only deformed normals and native damping records."""
import numpy as np,json
from ansys.mapdl import reader
from analyze import deriv,writecsv,records
from common import *
rows=[];damping=[]
for file in HERE.glob('*_fields.json'):
 d=json.loads(file.read_text());folder=OLD/'CORRECTED_NATIVE_CONTACT_ATTEMPTS'/d['case'];r=reader.read_binary(folder/'crack.rst');un,u=r.nodal_solution(r.nsets-1);u=dict(zip(un,u));x=dict(zip(r.mesh.nnum,r.mesh.nodes));pairs={p['contact_element']:p for p in json.loads((folder/'pairing.json').read_text())}
 for p in d['points']:
  pair=pairs[p['element']];ud=np.array([x[n]+u[n] for n in pair['upper']]);t=ud.T@deriv(p['target_xi'],p['target_eta']);normal=np.cross(t[:,0],t[:,1]);normal/=np.linalg.norm(normal)
  rows.append(dict(case=d['case'],element=p['element'],sample=p['sample'],deformed_target_nx=normal[0],deformed_target_ny=normal[1],deformed_target_nz=normal[2],reference_ny=1,max_component_change=float(np.max(abs(normal-[0,1,0]))),provenance='DERIVED_POSITIVE_Y_NORMAL; solver small-deformation reference normal remains+Y'))
 for i,time in enumerate(r.time_values):
  mn=records(r,i,'EMN');damping.append(dict(case=d['case'],time=float(time),native_SDAMP_max=float(max(abs(mn[e][159:163]).max() for e in pairs)),interpretation='Native SDAMP coefficient record,not a separately reported artificial stabilization energy'))
writecsv('DEFORMED_CONTACT_NORMALS.csv',rows);writecsv('NATIVE_DAMPING_RECORDS.csv',damping)
gate=json.loads((HERE/'STAGE6C_CONTACT_ADMISSION.json').read_text());gate['criteria'].append(dict(name='separate_stabilization_energy',outcome='BLOCKED',evidence='NATIVE_DAMPING_RECORDS.csv shows contact SDAMP coefficients; separately identified artificial stabilization energy was not recovered and is not invented.'))
save(HERE/'STAGE6C_CONTACT_ADMISSION.json',gate)
print('Exported deformed normals and native damping coefficients; separate stabilization-energy limitation retained')
