"""Read-only native PNG gallery; no solver calls or generated fluid states."""
import json
from pathlib import Path
import streamlit as st
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'MICROCAPSULE_REAL_ANSYS_SIMULATION'
def render():
    folder=BASE/'12_animation_videos/native_pixel_diagnostic_v1'
    manifest=folder/'FRAME_TO_DAT.json'
    if not manifest.is_file():return
    rows=json.loads(manifest.read_text())
    with st.expander('Inspect actual native Fluent states and opening pixels',expanded=False):
        st.caption('Completed source: CFD01_L0_A07, separate from the running diagnostic. Prescribed opening; failed resolution screen. Only recorded Fluent pixels are displayed.')
        index=st.slider('Saved state index',0,len(rows)-1,len(rows)-1,key='native-pixel-state-index')
        row=rows[index];path=(BASE/row['frame']).resolve()
        if not path.is_relative_to(BASE.resolve()):raise ValueError('Invalid registered image path')
        st.write(f"Physical time {row['physical_time_s']*1e6:.3f} microseconds; native step {row['step']}")
        st.image(str(path),caption='Full native cavity view and8x nearest-neighbor opening pixels; no temporal interpolation')
        st.code(row['dat']+'\nSHA256 '+row['dat_sha256'])
        st.download_button('Download frame-to-DAT proof',manifest.read_bytes(),file_name='FRAME_TO_DAT.json',key='native-pixel-manifest')
        gif=folder/'native_capsule_opening_preview.gif'
        st.download_button('Download native-pixel GIF',gif.read_bytes(),file_name=gif.name,mime='image/gif',key='native-pixel-gif')
