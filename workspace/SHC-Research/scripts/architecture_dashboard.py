"""First-party read-only projections. No upstream assets or solver controls."""
import json
import streamlit as st

@st.fragment(run_every=15)
def render(request,view):
    try:d=request('/architecture/status')
    except Exception as error:
        st.warning('Architecture F observations unavailable: '+type(error).__name__);return
    st.subheader('Architecture F · '+view)
    st.caption('Read-only projection · observed '+d['observed_at']+' · local analysis is a proposal, not scientific approval')
    from shc.local_team_status import snapshot as local_team_snapshot
    team=local_team_snapshot()
    if team.get('status')=='EXECUTED_RECORD':
        with st.expander('Skill-backed local scientific team · actual job status'):
            st.write('Prefect job',team['prefect_job_id'],team['prefect_state'])
            st.write('Last local model used',team['model_used'])
            st.dataframe(team['roles'],hide_index=True)
            st.write('Fixed verification chain',team['verification_state'])
            st.caption('Role rows are recorded proposals; the job state is queried from Prefect. MCP context is retrieved by the deterministic host. Direct model tool-call qualification failed; no arbitrary tool execution is enabled. Physical validation remains open.')
    proof=d.get('numerical_verification');analysis=(d.get('analyses') or [{}])[0]
    if d.get('execution_batches'):
        st.write('Actual all-agent execution batches')
        st.dataframe(d['execution_batches'],hide_index=True)
        st.caption('Initial failed attempts and explicit completions are separate. Passed numerical benchmarks do not establish physical healing.')
    a,b,c=st.columns(3);a.metric('Elastic numerical patch','WORKING' if proof and proof['passed'] else 'UNVERIFIED')
    b.metric('Physical validation',d['physical_validation']);c.metric('Local analysis',analysis.get('status','UNVERIFIED'))
    if d.get('legacy_matlab_regression'):
        regression=d['legacy_matlab_regression'];st.dataframe(regression['suites'],hide_index=True)
        if not regression['passed']:st.error('Existing MATLAB regression gate FAILED: two optimizer tests cannot find installed Optimization Toolbox functions. Historical53/53 is not the current desktop result.')
    if view=='Star Office':
        st.caption('First-party office-style activity board; no Star-Office-UI artwork or upstream state hooks are installed.')
        roles=['discovery','paper_analysis','physics','matlab','structural','cfd','independent_validation']
        for start in [0,4]:
            cols=st.columns(4)
            for col,role in zip(cols,roles[start:start+4]):
                with col.container(border=True):
                    st.write(role.replace('_',' ').title());st.write(analysis.get('stages',{}).get(role,'UNVERIFIED'))
                    st.caption('Recorded proposal status; no simulated agent activity')
    elif view=='JARVIS':
        st.caption('First-party telemetry view; every value comes from stored observations or Prefect records.')
        st.code('PREFECT → NUMERICAL EXECUTION\nLOCAL REASONER → EVIDENCE-LINKED PROPOSALS\nHUMAN REVIEW → HASH-BOUND VERIFICATION INTENT\nPHYSICAL VALIDATION → UNVERIFIED')
        st.dataframe(d.get('workers',[]),hide_index=True);st.dataframe(d.get('execution_ownership',[]),hide_index=True)
    else:
        st.write('Use `/research analyze` in the authorized private Telegram chat for the bounded, existing-source seven-role review. It cannot start a new simulation.')
        from shc.literature_status import snapshot as literature_snapshot
        literature=literature_snapshot()
        st.subheader('Local paper collection · recorded evidence')
        if literature.get('status')=='EXECUTED':
            c1,c2,c3=st.columns(3)
            c1.metric('Indexed text records',literature['indexed_documents'])
            c2.metric('Original PDFs recovered',literature['open_access_pdfs_recovered'])
            c3.metric('Local review drafts',literature['draft_papers_recorded'])
            st.caption(f"{literature['publications_with_publisher_pdf_bytes']} publications have recovered PDF bytes. The original-PDF metric counts exact historical hash matches; other revisions and parser refusals remain separate.")
            st.write('Actual Prefect review job',literature['review_job'])
            st.write('MATLAB baseline',literature['matlab'])
            st.write('Independent mathematical checks',literature['independent_checks'])
            st.write('Separate native Fluent VOF smoke',literature.get('capillary_smoke',{'status':'UNVERIFIED'}))
            st.caption('A ten-step smoke test does not establish capillary transport accuracy, mass-balance closure, mesh/time-step independence or target DCPD validation.')
            st.caption('39 readable text derivatives are not39 original-PDF scientific reviews. Draft excerpts require review; no target material parameter has been automatically approved.')
            st.dataframe([{k:p.get(k) for k in ['doc_id','f_id','status','chunks_recorded','chunks_total','chunks_failed','exact_excerpts','rejected_excerpts']} for p in literature['papers']],hide_index=True)
            with st.expander('Download versioned research outputs'):
                from pathlib import Path
                root=Path(__file__).resolve().parents[1]
                sources={
                    'Latest execution results and blockers':'research/literature/v20261109_master_01/CURRENT_RESULTS_AND_BLOCKERS.md',
                    '14-part acceptance record':'research/literature/v20261109_master_01/MASTER14_ACCEPTANCE_REPORT.md',
                    'Updated 14-part gate matrix':'research/literature/v20261109_master_01/PART_REQUIREMENTS_MATRIX_V2.csv',
                    'Current paper inventory':'research/literature/v20261109_master_01/paper_manifest_v3.csv',
                    'Recovered mechanical data — different material system':'research/literature/v20261109_master_01/D13_MECHANICAL_DATA.csv',
                    'Physics model comparison':'research/literature/v20261108_corpus_01/PHYSICS_MODEL_SELECTION.md',
                    'Independent mathematical checks':'research/literature/v20261108_corpus_01/INDEPENDENT_CHECKS.json',
                    'Scientific blockers':'research/literature/v20261108_corpus_01/RESEARCH_GAP_ANALYSIS.md',
                    'Recovery and continuation':'research/literature/v20261108_corpus_01/RECOVERY_AND_CONTINUATION.md'}
                for label,relative in sources.items():
                    artifact=root/relative
                    if artifact.is_file() and artifact.stat().st_size<=20*1024**2:
                        st.download_button(label,artifact.read_bytes(),file_name=artifact.name,key='corpus-download-'+artifact.name+'-'+view)
                st.caption('Fixed local output allowlist. A downloaded report or draft is not scientific approval or physical validation.')
            with st.expander('Executed Fluent smoke images'):
                from pathlib import Path
                figure_root=Path(__file__).resolve().parents[1]/'research/literature/v20261109_master_01/capillary/smoke_02'
                for relative,caption in [
                    ('mesh_connectivity.png','Actual solver-input node/face connectivity. The full view stretches the vertical display; dimensions are labelled.'),
                    ('visuals_v2/native_liquid_volume_fraction.png','Native ANSYS Fluent secondary-phase volume fraction after ten synthetic startup steps. This is not a calibrated capsule-release result.')]:
                    figure=figure_root/relative
                    if figure.is_file() and figure.stat().st_size<=10*1024**2:st.image(str(figure),caption=caption)
                st.caption('Saved case/data hashes and native image provenance are retained. Mesh/time convergence and physical validation remain open.')
        else:st.warning('Collection observations unavailable; status UNVERIFIED.')
    if proof:
        st.write('Actual solver case: ',proof['case_id']);st.write('Prefect run: ',proof['prefect_run_id'])
        st.dataframe(proof['meshes'],hide_index=True)
        st.caption(proof['scope']);st.caption(proof['gci'])
    st.dataframe(d.get('analyses',[]),hide_index=True)
    if d.get('analyses'):
        with st.expander('Read the actual role proposals and review identity'):
            selected=st.selectbox('Analysis request',[r['request_id'] for r in d['analyses']],key='architecture-analysis-'+view)
            if st.button('Read stored proposals and evidence identity',key='architecture-proposals-'+view):st.json(request('/architecture/analysis/'+selected))
            st.caption('Read-only view. Owner decisions use scripts/review_architecture_analysis.py with the exact input SHA. Approval is limited to verification intent; no solver is automatically submitted.')
    st.warning('Crack-triggered rupture, finite-supply Fluent handoff, target ROMP curing and fracture recovery remain BLOCKED by missing target evidence.')
    with st.expander('Immutable source evidence'):
        query=st.text_input('Search the verified source bundle',max_chars=160,key='architecture-evidence-'+view)
        if st.button('Retrieve original supporting locations',key='architecture-source-'+view):st.json(request('/architecture/evidence?q='+__import__('urllib.parse',fromlist=['quote']).quote(query)))
    with st.expander('Recorded stage events'):
        rows=[{**r,'detail':json.loads(r['detail'])} for r in d.get('events',[])]
        st.json(rows[:30])
