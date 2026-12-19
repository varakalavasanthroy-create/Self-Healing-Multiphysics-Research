"""Read-only actual finite-capsule results in the existing private dashboard."""
import json,urllib.request
from pathlib import Path
import streamlit as st
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
def read(p):
    try:return json.loads(p.read_text(encoding='utf-8'))
    except (FileNotFoundError,json.JSONDecodeError):return None
@st.fragment(run_every=10)
def render():
    if not BASE.is_dir():return
    st.subheader('Actual capsule → crack · native Fluent')
    st.caption('Finite liquid in circular core. Shell openings are prescribed; mechanical rupture, curing and recovery remain uncomputed. Live flow state and last saved numerical state are shown separately.')
    rows=[];cases=[]
    for path in sorted((BASE/'08_fluent_cases').glob('*/execution.json')):
        d=read(path)
        if not d:continue
        dispatch=read(BASE/'17_execution_logs'/(path.parent.name+'_dispatch.json')) or {};identifier=dispatch.get('prefect_flow_id');flow='UNVERIFIED'
        if identifier:
            try:
                with urllib.request.urlopen('http://127.0.0.1:4200/api/flow_runs/'+identifier,timeout=2) as r:flow=json.load(r)['state']['type']
            except Exception:flow='UNVERIFIED_API_UNAVAILABLE'
        rows.append({'Case':path.parent.name,'Prefect':flow,'Native record':d['status'],'Last saved time (µs)':d.get('time_s',0)*1e6,'Last saved step':d.get('steps_completed',0)})
        cases.append((path.parent.name,d))
    st.dataframe(rows,hide_index=True)
    if not cases:return
    name,d=cases[-1];r=d.get('latest',{});st.write('Latest attempt:',name)
    if r:
        columns=st.columns(3);columns[0].metric('Core liquid [nL]',f"{r['capsule_liquid_m3']*1e12:.6f}");columns[1].metric('Crack filled [%]',f"{r['crack_filling_fraction']*100:.4f}");columns[2].metric('Saved time [µs]',f"{r['physical_time_s']*1e6:.3f}")
        image=(BASE/r['native_png']).resolve()
        if image.is_relative_to(BASE.resolve()) and image.is_file():st.image(str(image),caption='Unmodified native Fluent VOF frame at the recorded physical time')
    if d.get('reason'):st.error(d['reason'])
    proof=read(BASE/'14_numerical_verification'/f'{name}_acceptance.json')
    if proof:
        st.write('Release animation gate:',proof['release_animation_acceptance']);st.write('Conservation residual:',proof['max_abs_mass_balance_relative'])
    st.warning('Prescribed opening, parameterized material inputs. Mesh/time independence and target experimental validation are OPEN.')
    st.caption('Completed diagnostic movies below remain available while a newer refinement attempt is running. A diagnostic movie does not pass the scientific resolution gate.')
    for p in sorted((BASE/'12_animation_videos').glob('*/*.mp4')):
        st.write(p.parent.name+' · '+p.name);st.video(str(p));st.download_button('Download '+p.name,p.read_bytes(),file_name=p.name,mime='video/mp4',key='real-capsule-'+p.parent.name+p.name)
    from scripts.native_pixel_gallery import render as native_pixel_gallery
    native_pixel_gallery()
    with st.expander('Simulation audit and scientific basis'):
        for p in [BASE/'01_previous_output_audit/PREVIOUS_ANIMATION_FAILURE_AUDIT.md',BASE/'02_research_materials/MATERIAL_AND_GEOMETRY_BASIS.md',BASE/'15_reports/EXECUTION_REPORT.md']:
            if p.is_file():st.download_button(p.name,p.read_bytes(),file_name=p.name,key='real-capsule-doc-'+p.name)
