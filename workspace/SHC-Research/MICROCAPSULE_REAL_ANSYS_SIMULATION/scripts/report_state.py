"""Versioned observations; execution files and failed results are never replaced."""
import datetime,json,re,urllib.request
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent
def main():
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');rows=[]
    for p in sorted((BASE/'08_fluent_cases').glob('*/execution.json')):
        d=json.loads(p.read_text());r={'name':p.parent.name,'status':d['status'],'reason':d.get('reason'),'saved_steps':d.get('steps_completed'),'last_saved_time_s':d.get('time_s'),'actual_version':d.get('actual_solver_version'),'elapsed_s':d.get('elapsed_s'),'last_saved':d.get('latest')}
        dispatch=json.loads((BASE/'17_execution_logs'/f'{p.parent.name}_dispatch.json').read_text());r['prefect_flow_id']=dispatch['prefect_flow_id']
        try:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+r['prefect_flow_id'],timeout=5) as response:r['prefect_state']=json.load(response)['state']['type']
        except Exception:r['prefect_state']='UNVERIFIED_API_UNAVAILABLE'
        history=p.parent/'history.json'
        if history.exists():
            h=json.loads(history.read_text());r['saved_states']=len(h);r['distinct_nonzero_saved_times']=len({a['physical_time_s'] for a in h if a['physical_time_s']>0})
            f=p.parent/'liquid_flux.out'
            if f.exists():
                flux=np.loadtxt(f,skiprows=3,ndmin=2);selected=flux[flux[:,0]<=h[-1]['step']];net=float(selected[:,1:].sum())*d['configuration']['dt']*d['geometry']['equivalent_depth_m']/970.
                r['last_saved_diagnostic_mass_residual']=abs(h[-1]['total_liquid_m3']-h[0]['total_liquid_m3']-net)/h[0]['total_liquid_m3']
        acceptance=BASE/'14_numerical_verification'/f'{p.parent.name}_acceptance.json'
        if acceptance.exists():r['release_acceptance']=json.loads(acceptance.read_text())['release_animation_acceptance']
        evidence=BASE/'14_numerical_verification'/f'{p.parent.name}_evidence_animation.json'
        if evidence.exists():r['diagnostic_traceability']=json.loads(evidence.read_text())['status']
        r['actual_diagnostic_videos']=[v.relative_to(BASE).as_posix() for v in (BASE/'12_animation_videos'/p.parent.name).glob('*.mp4')]
        rows.append(r)
    campaign=BASE/'17_execution_logs/CRACK_CASE_CAMPAIGN.json';campaign=json.loads(campaign.read_text()) if campaign.exists() else None
    result={'observed_utc':stamp,'rows':rows,'campaign':campaign,'structural_rupture':'NOT_COMPUTED_PRESCRIBED_GEOMETRY','curing':'NOT_SIMULATED','mechanical_recovery':'NOT_CALCULATED','target_experimental_validation':'NOT_ESTABLISHED'}
    snap=BASE/'15_reports'/f'EXECUTION_SNAPSHOT_{stamp}.json';snap.write_text(json.dumps(result,indent=2),encoding='utf-8')
    lines=['# Actual capsule-release execution report','',f'Observed UTC: {stamp}. Software: ANSYS2026R1 / PyFluent0.43.0; Gmsh4.15.2. See source configuration and exact commands in17_execution_logs/*_prelaunch.json.','',
    '**This is a prescribed-opening finite-capsule flow demonstration. Mechanical rupture, curing, recovery and target experimental validation are not established.** No old reservoir-fed animation is presented as capsule release.','',
    '## Native attempts','', '| Case | Prefect | Native status | Last saved step / physical time | Original resolution gate | Diagnostic traceability / videos |','|---|---|---|---|---|---|']
    for r in rows:lines.append(f"| {r['name']} | {r['prefect_state']} | {r['status']} | {r.get('saved_steps')} / {r.get('last_saved_time_s')} s | {r.get('release_acceptance','NOT YET CHECKED')} | {r.get('diagnostic_traceability','NOT CHECKED')} / {len(r['actual_diagnostic_videos'])} |")
    for r in rows:
        lines+=['',f"### {r['name']}",f"Prefect: `{r['prefect_flow_id']}`. Source/results: `08_fluent_cases/{r['name']}`; data: `09_fluent_transient_data/{r['name']}`; fields: `10_raw_field_exports/{r['name']}`."]
        if r.get('reason'):lines.append('Recorded failure: '+r['reason'])
        for video in r['actual_diagnostic_videos']:lines.append('Actual diagnostic video: `'+video+'`. Original numerical gate remains unchanged; this is evidence visualization only.')
        if r.get('last_saved'):
            x=r['last_saved'];lines.append(f"Actual saved record: core liquid{x['capsule_liquid_m3']:.12g}m3; crack liquid{x['crack_liquid_m3']:.12g}m3; filled crack fraction{x['crack_filling_fraction']:.9g}; equivalent occupied crack length{x['equivalent_crack_liquid_length_m']:.9g}m; max saved speed{x['max_speed_m_s']:.9g}m/s. These are {'accepted demonstration outputs' if r.get('release_acceptance')=='PASSED' else 'partial or failed-run diagnostics, not accepted predictive results'}.")
            lines.append(f"Saved states: {r.get('saved_states')}; distinct nonzero times: {r.get('distinct_nonzero_saved_times')}; diagnostic mass residual at last saved time: {r.get('last_saved_diagnostic_mass_residual')}. A small residual alone does not pass the solve or animation gates.")
    lines+=['','## Geometry and inventory','',
    'CFD01 contains a conformal circular core cavity (radius88.2um), prescribed right shell opening,10um-aperture crack and a separate20um-wide left gas-access passage. The outer shell radius is90um. CAD shows the rectangular epoxy section and shell separately; only the connected void is the Fluent fluid region. No liquid inlet exists. Both pressure outlets impose gas-only backflow.','',
    'Initial liquid is confined to the core at t=0 and is read back from native solver memory. The fixed2D reporting depth is117.6um. It equates ideal disk inventory with the sphere core volume but does not make the2D flow a3D spherical solution. All evolved VOF, velocity and pressure values come from Fluent. Geometry defaults and fluid inputs are parameterized assumptions, not measured target formulation data.','',
    'The native solution-animation definition and automatic transient data-save definition were configured before stepping; see each attempt/animation_definition.json and autosave_definition.json. Native PNG frames and explicit DAT states have independent hashes and time mappings. Video export is conditional on10 nonidentical nonzero states, actual capsule depletion/crack gain, meaningful penetration, global liquid balance and every physical step meeting residual criteria.','',
    '## Progression and open stages','']
    for c in ['CFD01','CFD02','CFD03','CFD04','CFD05','CFD06','CFD07','CFD08','CFD09','CFD10']:
        matches=[r for r in rows if r['name'].startswith(c+'_')]
        lines.append(f"* {c}: {matches[-1]['status'] if matches else 'NOT STARTED'}." )
    lines+=['','CFD02–05 are an explicitly bounded sequential follow-on. They cannot launch unless the actual CFD01 solve, release checks, video readback and native saved-data readback succeed. They have different saved paths/geometry. Any failure stops dependent cases; no automatic numerical retries occur. CFD06–10 remain separate future models and are not represented by renamed copies.','',
    'Mechanical S0–S5 status is in03_mechanical_geometry/MECHANICAL_READINESS.md. Compatible PMMA/DCPD shell fracture and interface calibration is missing. No predefined opening is called a computed rupture. There is no fabricated mechanical or combined fracture/healing movie.','',
    'MATLAB comparison/encoding source is13_matlab_validation/validateAndEncode.m. Its actual run record appears only after successful execution. The ideal straight reservoir-slit equation is a separate limiting reference; exact agreement with a finite capsule/entrance/gas-replacement geometry is not claimed. Numerical mesh/time independence remains open even if release-animation checks pass.','',
    'Existing G01–G12 and literature files remain preserved. New material evidence basis:02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md. Previous-output audit:01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md.','',
    'The existing private dashboard was extended with actual Prefect states and saved native data. Its component test is16_dashboard/COMPONENT_TEST.json. Phone connection/rendering was not tested here. Existing slit output is collapsed and labelled as a historical benchmark. No public endpoint or new Windows startup service was created.','',
    'Reproduction: use the reviewed scripts/capsule_geometry.py for a fresh geometry/mesh folder; scripts/dispatch.py for a new attempt ID under Prefect; scripts/finalize_after.py for acceptance/rendering; scripts/continue_campaign.py is a single reserved bounded campaign. Existing attempt IDs refuse overwrite. Do not rerun a running case or clear its reservation. All solver execution and dependent checks run as local Python/Prefect processes independently of Codex availability. A stopped solver is never automatically replayed.']
    report='\n'.join(lines)+'\n';(BASE/'15_reports'/f'EXECUTION_REPORT_{stamp}.md').write_text(report,encoding='utf-8');(BASE/'15_reports/EXECUTION_REPORT.md').write_text(report,encoding='utf-8')
    print(json.dumps({'snapshot':str(snap),'native_attempts':len(rows),'campaign_status':campaign.get('status') if campaign else None},indent=2))
if __name__=='__main__':main()
