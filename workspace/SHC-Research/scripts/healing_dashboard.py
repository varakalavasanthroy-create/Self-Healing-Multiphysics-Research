"""Fixed local artifacts only, no execution/upload/endpoints added."""
from pathlib import Path
import json,re
import streamlit as st
from shc.healing_status import snapshot,BASE
@st.fragment(run_every=15)
def render():
    data=snapshot()
    if data['status']=='NOT_STARTED':return
    st.subheader('Capsule-healing simulation · actual solver records')
    st.caption('Prefect states are queried from its API. Native physical times and completed steps come from solver readback. An open port is not a running simulation.')
    st.dataframe(data['runs'],hide_index=True)
    if data.get('campaign'):
        st.write('Actual space/time verification campaign',data['campaign'])
    if data.get('postprocessing'):st.write('Dependent rendering and backup job',data['postprocessing'])
    with st.expander('Fracture, transport, curing and recovery gates'):
        st.json(data['stages']);st.write('Physical validation:',data['physical_validation'])
    intact=BASE/'mechanical/reused_intact_01/intact_geometry_mesh_stress.png'
    if intact.is_file():
        with st.expander('Actual preserved structural geometry, mesh and stress'):
            st.image(str(intact),caption='Replotted real intact elastic results with verified source hashes. No crack propagation or rupture was simulated.')
    options=[p.name for p in sorted((p for p in (BASE/'animations').iterdir() if (p/'frame_manifest.json').is_file()),key=lambda p:p.stat().st_mtime,reverse=True)]
    if options:
        selected=st.selectbox('Recorded field animation',options,key='healing_animation')
        folder=BASE/'animations'/selected
        name=selected.rsplit('_v',1)[0];native=BASE/'fluent'/name
        with st.expander('Native mesh, conservation and residual evidence'):
            if (native/'mesh.json').is_file():st.json(json.loads((native/'mesh.json').read_text()))
            check=native/'mesh-check.trn'
            if check.is_file():
                text=check.read_text(errors='replace')
                values=re.findall(r'minimum volume \(m3\):\s*([0-9.eE+-]+)',text)
                if values:st.write('Native minimum cell volume [m³ at unit reference depth]:',float(values[-1]))
                quality=re.findall(r'Minimum Orthogonal Quality\s*=\s*([0-9.eE+-]+)',text)
                if quality:st.write('Native minimum orthogonal quality:',float(quality[-1]))
                st.caption('For 2D the unit-depth volume is a cross-sectional area per depth. A positive-volume check alone is not mesh convergence.')
            reused=native/'mesh_quality_identical_geometry.json'
            if reused.is_file():st.json(json.loads(reused.read_text()))
            if (native/'comparison.json').is_file():st.json(json.loads((native/'comparison.json').read_text()))
            if name=='coarse_01':
                from shc.healing_registry import retrieve
                try:
                    record=retrieve('capsule_healing_20261109_01:coarse_01')
                    st.write('Existing research registry · supporting artifact hashes:',record['artifacts_integrity_verified'])
                    st.caption(record['claim_scope'])
                except (OSError,ValueError,KeyError):st.warning('Numerical registry evidence unavailable; no provenance verification claimed.')
            residual=native/'native_step_end_residuals.csv'
            if residual.is_file() and residual.stat().st_size<50*1024**2:
                import pandas as pd
                values=pd.read_csv(residual).set_index('step')[['continuity','x_velocity','y_velocity']]
                st.line_chart(values)
                st.caption('Actual native step-end scaled residuals. Separate mass balance and mesh/time checks are required.')
            comparison=BASE/'validation/coarse_matlab_comparison_01/fluent_matlab_conservation.png'
            if name=='coarse_01' and comparison.is_file():st.image(str(comparison),caption='Actual native histories compared with executed MATLAB output; single-grid comparison, not physical validation.')
        frames=sorted((folder/'frames').glob('frame_*.png'))
        if frames:st.image(str(frames[-1]),caption='Latest saved native field. Synthetic capillary benchmark; no computed capsule rupture or cure.')
        video=folder/'computed_capillary.mp4'
        if video.is_file():
            st.video(str(video));st.download_button('Download native-field MP4',video.read_bytes(),file_name=selected+'.mp4',mime='video/mp4')
        if (folder/'preview.gif').is_file():st.download_button('Download GIF preview',(folder/'preview.gif').read_bytes(),file_name=selected+'.gif',mime='image/gif')
    st.caption('Files stay in the existing local dashboard. No public URL or new network connection is enabled.')
