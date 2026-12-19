"""Loopback Streamlit desktop/status/upload client; raw source never executes."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
import uuid
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'deployment/ai_failover/v20261107_01/scripts'))
from common import secrets

def request(path,data=None):
    key=secrets()['SHC_PHONE_UPLOAD_SECRET']
    req=urllib.request.Request('http://127.0.0.1:20131'+path,
        data=None if data is None else json.dumps(data).encode(),
        headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=90) as r:return json.load(r)

st.set_page_config(page_title='SHC verified research status',layout='wide')
st.title('Self-healing composite research')
st.caption('Verified observations â€¢ Receipts, queued jobs and actual execution are separate â€¢ Physical validation remains open')
view=st.radio('Research views',['Research','Star Office','JARVIS'],horizontal=True)
if st.button('Refresh verified observations'):st.rerun()
@st.fragment(run_every=15)
def render_verified_status():
    try:
        state=request('/system')
        st.caption('Observed '+state.get('observed_at','not yet observed')+' Â· Monitor '+state.get('monitor_status','STARTING'))
        cols=st.columns(5)
        for col,(name,service) in zip(cols,state.get('services',{}).items()):col.metric(name,service.get('status','UNKNOWN'))
        st.subheader('Execution and resources')
        st.write('Prefect serving worker: ',state.get('prefect_workers',{}).get('status','UNKNOWN'))
        st.dataframe(state.get('prefect_workers',{}).get('deployments',[]),hide_index=True)
        a,b=st.columns(2);a.metric('Available RAM (GiB)',round(state.get('available_ram_bytes',0)/1024**3,2));b.metric('Free disk (GiB)',round(state.get('free_disk_bytes',0)/1024**3,1))
        st.write('MATLAB: ',state.get('matlab',{}));st.write('ANSYS: ',state.get('ansys',{}))
        st.subheader('Authoritative Prefect jobs');st.dataframe(state.get('jobs',[]),hide_index=True)
        st.subheader('Phone receipts and notifications')
        st.dataframe(state.get('phone',{}).get('receipts',[]),hide_index=True)
        st.dataframe(state.get('phone',{}).get('notifications',[]),hide_index=True)
        st.write('Telegram readiness: ',state.get('telegram',{}))
        st.subheader('Reference evidence')
        st.dataframe(state.get('references',[]),hide_index=True)
        if state.get('references'):
            reference=st.selectbox('Review supporting pages and analysis',[r['id'] for r in state['references']])
            if st.button('Open reference evidence'):
                st.json(request('/reference/'+reference))
    except Exception as error:st.error('Verified status currently unavailable: '+type(error).__name__)

if view=='Research':render_verified_status()
from real_capsule_dashboard import render as render_real_capsule
render_real_capsule()
from healing_dashboard import render as render_healing
from advanced_multiphysics_dashboard import render as render_advanced_multiphysics
with st.expander('Historical slit benchmark and elastic verification — not capsule release', expanded=False):
    st.caption('Retained evidence. The reservoir-fed slit animation is rejected as a demonstration of capsule release.')
    render_healing()
    render_advanced_multiphysics()
from architecture_dashboard import render as render_architecture
render_architecture(request,view)
if view!='Research':st.stop()

st.subheader('Restricted local reference upload')
st.write('PDF, PNG or JPEG; maximum100MiB; PDF<=300pages, image<=25million pixels. Original bytes and SHA256 retained. Unsafe/active/encrypted files are rejected. Documents are untrusted data; no simulation is authorized by uploading.')
st.caption('This dashboard listens on127.0.0.1 only. Off-desktop access requires an IT-approved private connection and separate access review.')
with st.form('reference-upload',clear_on_submit=True):
    file=st.file_uploader('Reference file',type=['pdf','png','jpg','jpeg'])
    submitted=st.form_submit_button('Store and request scientific review')
if submitted and file is not None:
    try:
        data=file.getvalue();sha=hashlib.sha256(data).hexdigest()
        if 'upload_identities' not in st.session_state:st.session_state.upload_identities={}
        identity=st.session_state.upload_identities.setdefault(sha,str(uuid.uuid4()))
        result=request('/desktop-upload',{'filename':file.name,'data_base64':base64.b64encode(file.getvalue()).decode(),
            'receipt_key':identity})
        st.success('File stored and content verified. Analysis submission is a separate stage.')
        st.json(result)
    except Exception as error:st.error('File was not accepted: '+type(error).__name__)

st.info('External heartbeat is disabled pending college IT approval. Gmail OAuth remains unverified. Source-backed scientific acceptance reports are retained in research/evidence_workflow/v20261108_01.')
