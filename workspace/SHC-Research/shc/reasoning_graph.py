"""Typed, checkpointed epistemic coordination; contains no solver submission."""
from contextlib import contextmanager
import json
import os
import sqlite3
from typing import TypedDict,Literal
from uuid import UUID
from pydantic import BaseModel,ConfigDict,Field,model_validator
from langgraph.graph import StateGraph,START,END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.types import interrupt,Command
from shc.architecture_state import BASE,ROOT,Registry,sha,file_sha,local_database,utc
from shc.local_reasoning import contract,propose

ROLES=('discovery','paper_analysis','physics','matlab','structural','cfd','independent_validation')


class ReasoningRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    request_id:str
    input_sha:str=Field(pattern=r'^[0-9a-f]{64}$')
    problem:str=Field(min_length=10,max_length=1500)
    evidence:list[dict]=Field(max_length=12)
    bundle_sha256:str=Field(pattern=r'^[0-9a-f]{64}$')
    specification_sha256:str=Field(pattern=r'^[0-9a-f]{64}$')
    numeric_manifest_sha256:str=Field(pattern=r'^[0-9a-f]{64}$')
    backend:Literal['qualified_local','existing_hermes']
    @model_validator(mode='after')
    def immutable_input(self):
        UUID(self.request_id)
        body=self.model_dump(exclude={'input_sha'})
        if sha(body)!=self.input_sha:raise ValueError('Reasoning input identity changed')
        contract().validate_payload({'problem':self.problem,'evidence':self.evidence,'delegation_depth':0})
        return self


class ResearchState(TypedDict,total=False):
    request_id:str
    input_sha:str
    problem:str
    evidence:list[dict]
    bundle_sha256:str
    specification_sha256:str
    numeric_manifest_sha256:str
    backend:str
    proposals:list[dict]
    stages:dict
    steps:int
    status:str
    decision_id:str
    intent:dict


def verified_payload():
    from shc.evidence import EvidenceBundle,PACKAGE,scoped_file
    path=PACKAGE/'sources/accepted_evidence.json';bundle=EvidenceBundle.model_validate_json(path.read_text(encoding='utf-8'))
    papers={p.paper_id:p for p in bundle.papers};rows=[]
    for paper in bundle.papers:
        if file_sha(scoped_file(paper.full_text_path))!=paper.sha256:raise ValueError('Immutable full-text source changed')
        if paper.extracted_text_path and file_sha(scoped_file(paper.extracted_text_path))!=paper.extracted_text_sha256:raise ValueError('PDF text derivative changed')
    for fact in bundle.facts:
        p=papers[fact.paper_id]
        rows.append({'evidence_id':fact.fact_id,'paper_id':fact.paper_id,
            'source_location':p.doi+'; '+str(fact.location.model_dump())[:700]+'; SHA256 '+p.sha256,
            'fact':('UNAPPROVED TARGET TRANSFER. '+fact.location.quote)[:1200]})
    return rows,file_sha(path)


def build_graph(registry,checkpointer,reviewer=propose):
    def verify(state):
        UUID(state['request_id']);rows,bundle_hash=verified_payload()
        if state['bundle_sha256']!=bundle_hash or sha(rows)!=sha(state['evidence']):raise ValueError('Evidence changed since intake')
        if file_sha(BASE/'ELASTIC_PROOF_SPECIFICATION.md')!=state['specification_sha256']:raise ValueError('Physics specification changed')
        registry.event(state['request_id'],'graph.evidence','WORKING',{'activity':'COMPLETED','source_count':len(rows),'source_integrity_verified':True})
        return {'status':'WORKING','proposals':state.get('proposals',[]),'stages':state.get('stages',{}),'steps':state.get('steps',0)}
    def role_node(role):
        def run(state):
            count=state.get('steps',0)+1
            if count>15:raise RuntimeError('Finite scientific step budget exhausted')
            with registry.db() as d:
                previous=d.execute('SELECT detail FROM events WHERE case_id=? AND stage=? ORDER BY seq DESC LIMIT 1',
                    (state['request_id'],'agent.'+role)).fetchone()
            if previous and json.loads(previous[0]).get('activity')=='STARTED':
                # A crash between network side effect and checkpoint is ambiguous.
                # LangGraph checkpointing alone does not make model calls exactly once.
                return {'status':'BLOCKED','steps':count,'stages':{**state.get('stages',{}),role:'BLOCKED'},
                    'proposals':[*state.get('proposals',[]),{'role':role,'status':'PRIOR_INFERENCE_OUTCOME_UNKNOWN','no_automatic_replay':True}]}
            registry.event(state['request_id'],'agent.'+role,'WORKING',{'activity':'STARTED','backend':state['backend']})
            payload={'problem':state['problem'],'evidence':state['evidence'],'delegation_depth':0}
            try:result=reviewer(role,payload,backend=state['backend'])
            except Exception as error:result={'role':role,'status':'BLOCKED_BEFORE_INFERENCE','error_category':type(error).__name__,'reason':str(error)[:300]}
            ok=result.get('status')=='PROPOSAL_SCHEMA_VERIFIED'
            stages={**state.get('stages',{}),role:'WORKING' if ok else 'BLOCKED'}
            registry.event(state['request_id'],'agent.'+role,'WORKING' if ok else 'BLOCKED',{'activity':'COMPLETED' if ok else 'STOPPED','result_status':result.get('status'),'scientific_approval':False})
            return {'proposals':[*state.get('proposals',[]),result],'stages':stages,'steps':count,'status':'WORKING' if ok else 'BLOCKED'}
        return run
    def blocked(state):return {'status':'BLOCKED','intent':{'allowed':False,'reason':'A local proposal failed/needs review. No automatic inference or solver replay.'}}
    def gate(state):
        registry.event(state['request_id'],'graph.review','BLOCKED',{'activity':'AWAITING_APPROVAL','input_sha':state['input_sha'],'scope':'Homogeneous verification only; no material-law adoption'})
        ident=interrupt({'graph_id':state['request_id'],'input_sha':state['input_sha'],'scope':'APPROVE_VERIFICATION_ONLY or REJECT','numeric_manifest_sha256':state['numeric_manifest_sha256']})
        if not isinstance(ident,str):raise PermissionError('Only a stored authenticated decision ID may resume')
        decision=registry.get_decision(ident,state['request_id'],state['input_sha'])
        approved=decision['decision']=='APPROVE_VERIFICATION_ONLY'
        registry.event(state['request_id'],'graph.review','WORKING' if approved else 'DEFERRED',{'activity':'DECISION_RECORDED','decision_id':ident,'actor':decision['actor']})
        return {'decision_id':ident,'status':'WORKING' if approved else 'DEFERRED',
            'intent':{'allowed':approved,'template_id':'cubic_homogeneous_patch_v1','numeric_manifest_sha256':state['numeric_manifest_sha256'],
                'authorization_scope':'Synthetic homogeneous elastic verification only','scheduler':'Prefect only','submitted_by_graph':False}}
    graph=StateGraph(ResearchState);graph.add_node('verify_evidence',verify);graph.add_edge(START,'verify_evidence')
    for role in ROLES:graph.add_node(role,role_node(role))
    graph.add_edge('verify_evidence',ROLES[0]);graph.add_node('blocked',blocked);graph.add_node('review',gate)
    for i,role in enumerate(ROLES):
        target=ROLES[i+1] if i+1<len(ROLES) else 'review'
        graph.add_conditional_edges(role,lambda s,t=target:'blocked' if s['status']=='BLOCKED' else t)
    graph.add_edge('blocked',END);graph.add_edge('review',END)
    return graph.compile(checkpointer=checkpointer)


@contextmanager
def graph_runtime(registry=None,checkpoint=None,reviewer=propose):
    reg=registry or Registry();path=local_database(checkpoint or BASE/'private/langgraph.sqlite')
    conn=sqlite3.connect(path,check_same_thread=False,timeout=15);conn.execute('PRAGMA journal_mode=WAL')
    # Disable pickle and allow only the native safe interrupt record beyond JSON primitives.
    serde=JsonPlusSerializer(pickle_fallback=False,allowed_json_modules={('langgraph.types','Interrupt')},allowed_msgpack_modules={('langgraph.types','Interrupt')})
    try:yield build_graph(reg,SqliteSaver(conn,serde=serde),reviewer)
    finally:conn.close()


def run(request,decision_id=None,reviewer=propose,registry=None,checkpoint=None):
    request=ReasoningRequest.model_validate(request).model_dump()
    reg=registry or Registry();UUID(request['request_id'])
    config={'configurable':{'thread_id':request['request_id']},'recursion_limit':20}
    with graph_runtime(reg,checkpoint,reviewer) as graph:
        if decision_id:
            reg.get_decision(decision_id,request['request_id'],request['input_sha'])
            result=graph.invoke(Command(resume=decision_id),config,durability='sync')
        else:
            previous=graph.get_state(config)
            if previous.values:
                result=graph.invoke(None,config,durability='sync') if previous.next and not any(t.interrupts for t in previous.tasks) else previous.values
            else:result=graph.invoke(request,config,durability='sync')
        state=graph.get_state(config);pending=[{'id':v.id,'value':v.value} for task in state.tasks for v in task.interrupts]
        if pending:result={**state.values,'status':'BLOCKED','pending_review':pending,'intent':{'allowed':False,'reason':'Authenticated hash-bound approval required'}}
        return {**result,'observed_at':utc(),'checkpoint_backend':'Local SQLite WAL; synchronous durability','scientific_validation':'UNVERIFIED','provider_failover_owner':'Existing OpenClaw routing; no new provider retry loop','standalone_codex_transfer':'UNSUPPORTED'}
