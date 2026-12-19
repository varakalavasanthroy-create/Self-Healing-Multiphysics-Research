"""Freeze a bounded three-grid study using the existing native solver adapter."""
from pathlib import Path
import json,hashlib,shutil,math
R=Path(__file__).resolve().parent;F=R/'MICROCAPSULE_REAL_ANSYS_SIMULATION';O=F/'remaining_stages_validation/v20261116_02';S=O/'07_numerical_verification/three_grid_native_study';M=O/'07_numerical_verification/controlled_spatial_preparation'
if S.exists():raise RuntimeError('Immutable campaign directory already exists')
S.mkdir()
configs=[]
for level in [1,2,3]:
 src=(F if level==1 else M)/'07_fluent_meshes'/f'CFD01_L{level}';dst=S/'07_fluent_meshes'/f'CFD01_L{level}';dst.mkdir(parents=True)
 pins={}
 for name in ['CFD01_fluent.msh','geometry.json','topology.npz']:
  p=src/name;shutil.copy2(p,dst/name);pins[name]=hashlib.sha256(p.read_bytes()).hexdigest()
 g=json.loads((dst/'geometry.json').read_text());bound=.4*math.sqrt(970*g['min_edge_m']**3/(math.pi*.032));assert 1.5e-9<=bound
 configs.append({'case_id':f'CFD01_L{level}_A01','level':level,'cells':g['cells'],'minSICN':g['minSICN'],'min_edge_m':g['min_edge_m'],'capillary_dt_screen_s':bound,'mesh_input_sha256':pins,'source_mesh':str(src)})
ref=json.loads((S/'07_fluent_meshes/CFD01_L1/geometry.json').read_text())
for level in [2,3]:
 g=json.loads((S/f'07_fluent_meshes/CFD01_L{level}/geometry.json').read_text())
 for key in ['D_m','t_m','Ro_m','Ri_m','aperture_m','crack_paths_m','gas_replacement','equivalent_depth_m','initialization','rupture_origin']:assert g[key]==ref[key],key
source=F/'scripts/run_capsule_native.py';original=source.read_text();s=original
s=s.replace("BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent",'BASE=Path('+repr(str(S))+');ROOT=Path('+repr(str(R))+')')
s=s.replace('a.level not in (0,1,2)','a.level not in (1,2,3)').replace('1<=a.steps<=5000','1<=a.steps<=6000')
s=s.replace("angle.option='value';angle.value=math.pi/3", "angle.option='value';angle.value=math.pi/3;state['native_angle_with_units']=angle.value.state_with_units();assert state['native_angle_with_units'][1]=='radian' and abs(state['native_angle_with_units'][0]-math.pi/3)<1e-12")
injection='''        # Diagnostic-only addition: native phase flux on every physical step.
        mesh_lines=(mesh/f'{a.case}_fluent.msh').read_text().splitlines();mesh_faces=[];inside=False
        for line in mesh_lines:
            if line.startswith('(13 (3 '):inside=True;continue
            if inside:
                if line.startswith('))'):break
                mesh_faces.append([int(v,16) for v in line.split()])
        mesh_faces=np.asarray(mesh_faces,dtype=np.int64);xyzp=top['points'];mids=xyzp[mesh_faces[:,:2]-1].mean(axis=1)
        def fsv(vn,domain='mixture'):return np.asarray(solver.fields.solution_variable_data.get_data(variable_name=vn,zone_names=['interior'],domain_name=domain)['interior'])
        fxy=fsv('SV_CENTROID').reshape(-1,2);fdd,findex=cKDTree(mids).query(fxy)
        if fdd.max()>1e-12 or len(np.unique(findex))!=len(mesh_faces):raise RuntimeError('Native face mapping failed')
        finverse=np.argsort(findex);aa=fsv('SV_AREA').reshape(-1,2)[finverse];c0=mesh_faces[:,2]-1;c1=mesh_faces[:,3]-1
        cut=(crack[c1].astype(int)-crack[c0].astype(int))*np.sign(np.sum(aa*(centres[c1]-centres[c0]),axis=1))
        np.savez_compressed(out/'native_cut_geometry.npz',faces=mesh_faces,cut_coefficients=cut,native_to_mesh=findex)
        with (out/'neck_phase_flux_per_step.csv').open('x')as fp:fp.write('step,time_s,unit_depth_phase2_into_crack_kg_s,represented_into_crack_m3_s\\n')
        def phase_flux_step(step):
            mass=float(fsv('SV_FLUX','phase-2')[finverse]@cut);volume=mass*g['equivalent_depth_m']/970.
            with (out/'neck_phase_flux_per_step.csv').open('a')as fp:fp.write(f'{step},{step*a.dt:.17g},{mass:.17g},{volume:.17g}\\n')
        phase_flux_step(0)
'''
s=s.replace('        histories=[]',injection+'        histories=[]')
s=s.replace('            converged_before=converged_now\n            if target%', '            converged_before=converged_now\n            phase_flux_step(target)\n            if target%')
adapter=S/'run_native_controlled.py';adapter.write_text(s)
config={'study_id':'controlled_three_grid_20261116_02','status':'PREPARED_NOT_LAUNCHED','physics':'Same prescribed-open180um capsule,1.8um shell,10um crack,20um left gas opening;970kg/m3,.004Pa s,.032N/m,60deg. No material law changes.','dt_s':1.5e-9,'steps':6000,'common_end_time_s':9e-6,'cadence':100,'processors':2,'max_iter':400,'retry_count':0,'cases':configs,'original_native_adapter':str(source),'original_adapter_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'derived_adapter_sha256':hashlib.sha256(adapter.read_bytes()).hexdigest(),'adapter_changes':['New output root only','Admit reviewed level3 mesh','Extend bounded steps5000->6000 solely to reach9us at common1.5ns below finest capillary screen','Read/assert native angle units without changing its intended value','Add diagnostic phase face-flux sampling each time step; no evolved field edits'],'interpretation':'Controlled finite-time spatial sensitivity study. Original4um gate and30us baseline remain unchanged. No numerical/physical convergence claim before results. Temporal convergence remains a separate study.'}
(S/'CAMPAIGN_CONFIG.json').write_text(json.dumps(config,indent=2));print(json.dumps({'cases':[(c['level'],c['cells'])for c in configs],'dt_s':config['dt_s'],'steps':config['steps'],'path':str(S)},indent=2))
