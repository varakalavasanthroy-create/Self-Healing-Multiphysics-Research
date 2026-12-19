"""Read-only projection of actual versioned numerical records; no new endpoint."""
from pathlib import Path
import json,urllib.request
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'research/advanced_multiphysics/v20261109_01'
def read(name):
    p=BASE/name
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None
@st.fragment(run_every=15)
def render():
    d=read('STRUCTURAL_EXECUTION.json')
    if not d:return
    st.subheader('Advanced multiphysics · verified numerical records')
    st.caption('Source runs are preserved. Simulation states, scientific gates and physical validation are separate.')
    rows=[]
    for label,file in [('Structural','RUN_RESERVED.json'),('Fluent restart diagnostic','FLUID_RESERVED.json')]:
        record=read(file)
        if not record:continue
        identifier=record['prefect_flow_id']
        try:
            with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=2) as r:status=json.load(r)['state']['type']
        except Exception:status='UNVERIFIED_API_UNAVAILABLE'
        rows.append({'Workflow':label,'Prefect state':status,'Run ID':identifier})
    st.dataframe(rows,hide_index=True)
    st.write('Recorded structural verification:',d['status'])
    st.dataframe([{'Mode':r['family'],'Mesh level':r['level'],'Elements':r['comparison']['elements'],'K error (%)':100*r['comparison']['signed_SIF_max_normalized_error'],'J error (%)':100*r['comparison']['J_relative_error']} for r in d.get('cases',[])],hide_index=True)
    st.warning('Fluent capillary spatial refinement FAILED. Capsule rupture, structural-to-fluid transfer, target curing, mechanical recovery and experimental validation remain BLOCKED. A short restart test does not close these gates.')
    probe=read('fluent/restart_guard_01/execution.json')
    if probe:st.write('Recorded Fluent restart probe:',{k:probe.get(k) for k in ['status','time_s','steps_completed','source_files_unchanged']})
    with st.expander('Actual result figure gallery',expanded=False):
        figures=read('FIGURE_MANIFEST.json') or []
        for f in figures:
            path=(ROOT/f['outputs'][0]).resolve()
            if not path.is_relative_to((BASE/'figures_v2').resolve()) or not path.is_file():continue
            st.image(str(path),caption=f['caption'])
            st.download_button('Download '+f['figure_id'],path.read_bytes(),file_name=path.name,key='advanced-'+f['figure_id'])
    with st.expander('Scientific report and reproducibility'):
        for name in ['FINAL_AUDIT.md','SCIENTIFIC_GAPS_AND_METHODS.md','RECOVERY_AND_REPRODUCTION.md','DELIVERABLE_STATUS.csv']:
            p=BASE/name
            if p.is_file():st.download_button(name,p.read_bytes(),file_name=name,key='advanced-report-'+name)
    media=ROOT/'simulation_capsule_healing/v20261109_01/animations/common_middle_03_v2'
    if (media/'computed_capillary.mp4').is_file():
        with st.expander('Actual middle-grid animation · convergence not established'):
            st.video(str(media/'computed_capillary.mp4'))
            st.download_button('Download computed slit MP4',(media/'computed_capillary.mp4').read_bytes(),file_name='common_middle_03_computed_capillary.mp4',mime='video/mp4')
