"""Predeclared geometry-preserving mesh correction, sequential native solves."""
import shutil,importlib.util,re,math
from common import *
from native_driver import solve
def main():
 source=HERE/'native_source';source.mkdir(exist_ok=False)
 for n in ['generate_cases.py','generate_cases_v2.py','verification_parameters.json']:shutil.copy2(OLD/'native_source'/n,source/n)
 code=(OLD/'run_contact.py').read_text().replace("'HOMOGENEOUS_CONTACT_BENCHMARK'","'CORRECTED_NATIVE_CONTACT_ATTEMPTS'")
 (HERE/'mesh_generator.py').write_text(code)
 spec=importlib.util.spec_from_file_location('mesh_generator',HERE/'mesh_generator.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 save(HERE/'MESH_STUDY_PLAN.json',dict(before_mesh_solves=True,levels=[1,2,3],radius_m=.001,depth_m=.002,radial_change='Quadratic radius spacing -> uniform radii; boundary coordinates updated with same affine strain, preserving physical geometry and loading.',force_unit_N=1e6,FTOLN_absolute_m=5e-10,FKN=1,acceptance_limit_m=1.5625e-9,limit_rule='min(original absolute limit,1e-4*actual smallest radial cell); no coarser-mesh relaxation',mesh_pressure_change_max=.05,enforcement_followup='Only if mesh study and conditioning acceptable: one FKN0.5 trial at finest mesh; compare physical response with unchanged FTOLN'))
 for scale in [1,2,3]:
  folder=module.generate('compression',scale,1)
  m=json.loads((folder/'manifest.json').read_text());nodes={}
  for n,(x,y,z,r,t) in m['nodes'].items():
   rr=math.sqrt(r/.001)*.001;nodes[int(n)]=(rr*math.cos(t),rr*math.sin(t),z)
  lines=[]
  for line in (folder/'crack.inp').read_text().splitlines():
   if line.startswith('N,'):
    n=int(line.split(',')[1]);line='N,'+str(n)+','+','.join(f'{v:.16e}' for v in nodes[n])
   if line.startswith('D,') and ',UY,' in line:
    n=int(line.split(',')[1]);line=f'D,{n},UY,{-0.001*nodes[n][1]:.16e}'
   if line.startswith('MP,EX,1,'):line='MP,EX,1,3400'
   if line=='R,1,,,1,.001':line='R,1,,,1,-5e-10'
   lines.append(line)
  (folder/'crack.inp').write_text('\n'.join(lines)+'\n');save(folder/'units_and_mesh.json',dict(force_unit_N=1e6,pressure_to_Pa=1e6,radial_spacing='UNIFORM',physical_geometry_unchanged=True,raw_header_caveat='Native stress values MN/m2; inherited Pa labels not valid without conversion',deck_sha256=sha(folder/'crack.inp')))
  solve(folder);print(folder.name,'NATIVE_SOLVED_NOT_QUALIFIED',flush=True)
if __name__=='__main__':main()
