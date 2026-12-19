"""Source-backed, append-only scientific evidence and recoverable job identities.

Published observations are never promoted to target-material measurements.
SQLite and pydantic are existing project dependencies. No LLM executes code here.
"""
from __future__ import annotations
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'research/evidence_workflow/v20261108_01'


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''): h.update(chunk)
    return h.hexdigest()


def canonical(data) -> str:
    return json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False)


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)


class Paper(Contract):
    paper_id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,80}$')
    doi: str = Field(pattern=r'^10\.\d{4,9}/\S+$')
    title: str = Field(min_length=8)
    authors: list[str] = Field(min_length=1)
    year: int = Field(ge=1800, le=2100)
    publication: str = Field(min_length=3)
    source_url: str = Field(pattern=r'^https://')
    full_text_path: str
    sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    authorized_access: Literal['OPEN_ACCESS', 'AUTHORIZED_LOCAL_COPY']
    full_text_format: Literal['TEXT', 'XML', 'BIOC_JSON', 'PDF_WITH_TEXT']
    extracted_text_path: str | None = None
    extracted_text_sha256: str | None = Field(default=None, pattern=r'^[0-9a-f]{64}$')
    metadata_verified_url: str = Field(pattern=r'^https://')
    material_system: str = Field(min_length=5)
    target_applicability: Literal['EXACT_TARGET', 'COMPARABLE', 'DIFFERENT_SYSTEM']
    limitations: str = Field(min_length=8)
    @model_validator(mode='after')
    def derivative(self):
        if bool(self.extracted_text_path)!=bool(self.extracted_text_sha256):raise ValueError('Text derivative path and hash must be paired')
        if self.full_text_format=='PDF_WITH_TEXT' and not self.extracted_text_path:raise ValueError('PDF evidence requires a traceable text derivative')
        return self


class Location(Contract):
    section: str = Field(min_length=1)
    page: str | None = None
    figure_table_equation: str | None = None
    passage_id: str | None = None
    quote: str = Field(min_length=8, max_length=1800)


class Fact(Contract):
    fact_id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,80}$')
    paper_id: str
    property_name: str = Field(min_length=3)
    value: float | None = None
    unit: Literal['1', 'm', 'Pa', 'Pa*s', 'kg/m3', 'N/m', 'J/m2', 's', 'K', 'rad', 'RELATIONSHIP', 'UNKNOWN']
    equation: str | None = None
    evidence_type: Literal['MEASURED', 'DERIVED', 'ASSUMED', 'UNKNOWN']
    composition: str = Field(min_length=3)
    conditions: str = Field(min_length=5)
    uncertainty: str = Field(min_length=4)
    confidence: Literal['HIGH', 'MODERATE', 'LOW', 'UNKNOWN']
    location: Location
    target_transfer: Literal['NOT_APPROVED', 'APPROVED_COMPARISON_ONLY'] = 'NOT_APPROVED'
    @model_validator(mode='after')
    def meaning(self):
        if self.evidence_type == 'UNKNOWN' and self.value is not None:
            raise ValueError('Unknown observations cannot carry invented values')
        if self.value is None and not self.equation and self.evidence_type != 'UNKNOWN':
            raise ValueError('A value or a source-backed relationship is required')
        if self.value is not None and (not math.isfinite(self.value) or self.unit in {'UNKNOWN','RELATIONSHIP'}):
            raise ValueError('Numerical observations require a finite value and physical unit')
        if not (self.location.page or self.location.figure_table_equation or self.location.passage_id):
            raise ValueError('Exact paper location required in addition to a section')
        return self


class Handoff(Contract):
    schema_version: Literal[1] = 1
    request_id: str
    stage: Literal['DISCOVERY','EXTRACTION','PHYSICS','MATLAB','STRUCTURAL','CFD','VALIDATION','OPTIMIZATION','REPORT']
    sender_role: Literal['discovery','analysis','physics','matlab','structural','cfd','validation','coordinator']
    evidence_ids: list[str]
    parent_case_ids: list[str]
    input_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    action: Literal['PROPOSE', 'INSPECT_STATUS', 'REQUEST_REVIEW']
    delegation_depth: Literal[0,1] = 0
    confidential: bool = True
    @model_validator(mode='after')
    def identity(self):
        UUID(self.request_id)
        allowed={'discovery':{'DISCOVERY'},'analysis':{'EXTRACTION'},'physics':{'PHYSICS'},
                 'matlab':{'MATLAB'},'structural':{'STRUCTURAL'},'cfd':{'CFD'},
                 'validation':{'VALIDATION'},'coordinator':{'DISCOVERY','REPORT','OPTIMIZATION'}}
        if self.stage not in allowed[self.sender_role]:raise ValueError('Role cannot propose this stage')
        if not self.confidential:raise ValueError('Research is local/private by default')
        return self


class EvidenceBundle(Contract):
    schema_version: Literal[1] = 1
    execution_id: str
    created_utc: str
    software_version: str
    papers: list[Paper]
    facts: list[Fact]
    @model_validator(mode='after')
    def references(self):
        ids=[p.paper_id for p in self.papers]
        if len(ids)!=len(set(ids)) or len({f.fact_id for f in self.facts})!=len(self.facts):
            raise ValueError('Duplicate scientific identities')
        if any(f.paper_id not in ids for f in self.facts):raise ValueError('Fact references absent paper')
        return self


class Evaluation(Contract):
    case_id: str
    model_version: str
    evidence_ids: list[str] = Field(min_length=1)
    assumptions: list[str] = Field(min_length=1)
    metrics: dict[str,float]
    metric_units: dict[str,str]
    classification: Literal['VERIFIED NUMERICALLY','CONSISTENT WITH ANALYTICAL MODEL','PHYSICALLY VALIDATED','REQUIRES REVIEW','INSUFFICIENT EVIDENCE']
    experimental_dataset_sha256: str | None = Field(default=None,pattern=r'^[0-9a-f]{64}$')
    held_out_dataset: bool = False
    @model_validator(mode='after')
    def interpretation(self):
        UUID(self.case_id)
        if set(self.metrics)!=set(self.metric_units):raise ValueError('Every metric requires a unit')
        if self.classification=='PHYSICALLY VALIDATED' and not(self.experimental_dataset_sha256 and self.held_out_dataset):
            raise ValueError('Physical validation requires independent experimental evidence')
        return self


def scoped_file(relative: str, root: Path = ROOT) -> Path:
    # Resolve junctions/symlinks before containment checks. No arbitrary machine files.
    p = (root / relative).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file():
        raise ValueError('Evidence must be an existing project-contained file')
    return p


class EvidenceStore:
    def __init__(self, database: Path, root: Path = ROOT):
        self.path, self.root = Path(database), Path(root).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS papers(id TEXT PRIMARY KEY,doi TEXT UNIQUE NOT NULL,data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS facts(id TEXT PRIMARY KEY,paper_id TEXT NOT NULL REFERENCES papers(id),data TEXT NOT NULL);
            CREATE VIRTUAL TABLE IF NOT EXISTS evidence_search USING fts5(fact_id UNINDEXED,text);
            CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,digest TEXT UNIQUE NOT NULL,state TEXT NOT NULL,prefect_run TEXT,result TEXT);
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,job_id TEXT NOT NULL,state TEXT NOT NULL,detail TEXT NOT NULL,created_utc TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS searches(id TEXT PRIMARY KEY,query TEXT NOT NULL,source TEXT NOT NULL,state TEXT NOT NULL,created_utc TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS evaluations(case_id TEXT PRIMARY KEY REFERENCES jobs(id),data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS result_facts(case_id TEXT NOT NULL REFERENCES evaluations(case_id),fact_id TEXT NOT NULL REFERENCES facts(id),PRIMARY KEY(case_id,fact_id));
            CREATE TRIGGER IF NOT EXISTS immutable_papers_update BEFORE UPDATE ON papers BEGIN SELECT RAISE(ABORT,'Evidence is append-only');END;
            CREATE TRIGGER IF NOT EXISTS immutable_papers_delete BEFORE DELETE ON papers BEGIN SELECT RAISE(ABORT,'Evidence is append-only');END;
            CREATE TRIGGER IF NOT EXISTS immutable_facts_update BEFORE UPDATE ON facts BEGIN SELECT RAISE(ABORT,'Evidence is append-only');END;
            CREATE TRIGGER IF NOT EXISTS immutable_facts_delete BEFORE DELETE ON facts BEGIN SELECT RAISE(ABORT,'Evidence is append-only');END;
            CREATE TRIGGER IF NOT EXISTS immutable_evaluations_update BEFORE UPDATE ON evaluations BEGIN SELECT RAISE(ABORT,'Evidence is append-only');END;
            CREATE TRIGGER IF NOT EXISTS immutable_evaluations_delete BEFORE DELETE ON evaluations BEGIN SELECT RAISE(ABORT,'Evidence is append-only');END;
            ''')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=15)
        try:
            db.execute('PRAGMA foreign_keys=ON');db.execute('PRAGMA journal_mode=WAL')
            with db:yield db
        finally:db.close()

    def add_paper(self, paper: Paper):
        path = scoped_file(paper.full_text_path, self.root)
        if digest(path) != paper.sha256:raise ValueError('Full-text checksum mismatch')
        if paper.extracted_text_path and digest(scoped_file(paper.extracted_text_path,self.root))!=paper.extracted_text_sha256:
            raise ValueError('Text derivative checksum mismatch')
        raw=canonical(paper.model_dump())
        with self.connect() as db:
            row=db.execute('SELECT data FROM papers WHERE id=?',(paper.paper_id,)).fetchone()
            if row:
                if row[0]!=raw:raise ValueError('Paper identity changed; use a versioned identifier')
                return
            db.execute('INSERT INTO papers VALUES(?,?,?)',(paper.paper_id,paper.doi.lower(),raw))

    def add_fact(self, fact: Fact):
        with self.connect() as db:
            row=db.execute('SELECT data FROM papers WHERE id=?',(fact.paper_id,)).fetchone()
            if not row:raise ValueError('Unknown supporting paper')
            paper=Paper.model_validate_json(row[0]);path=scoped_file(paper.full_text_path,self.root)
            if digest(path)!=paper.sha256:raise ValueError('Supporting full text changed')
            text_path=scoped_file(paper.extracted_text_path,self.root) if paper.extracted_text_path else path
            if paper.extracted_text_sha256 and digest(text_path)!=paper.extracted_text_sha256:raise ValueError('Text derivative changed')
            text=text_path.read_text(encoding='utf-8',errors='strict')
            # JSON BioC contains escaped newlines; normalize JSON string encoding too.
            if paper.full_text_format=='BIOC_JSON':text=json.dumps(json.loads(text),ensure_ascii=False)+str(json.loads(text))
            norm=lambda s:re.sub(r'\s+',' ',s).strip()
            if norm(fact.location.quote) not in norm(text):raise ValueError('Supporting quote not found in original full text')
            raw=canonical(fact.model_dump());old=db.execute('SELECT data FROM facts WHERE id=?',(fact.fact_id,)).fetchone()
            if old:
                if old[0]!=raw:raise ValueError('Fact identity changed; append a new version')
                return
            db.execute('INSERT INTO facts VALUES(?,?,?)',(fact.fact_id,fact.paper_id,raw))
            db.execute('INSERT INTO evidence_search VALUES(?,?)',(fact.fact_id,' '.join([paper.title,fact.property_name,fact.composition,fact.conditions,fact.location.quote])))

    def retrieve(self, query: str, limit: int = 5):
        if not 1<=limit<=20 or not 1<=len(query)<=200:raise ValueError('Bounded query/limit required')
        words=re.findall(r'\w+',query,flags=re.UNICODE)
        if not words:return []
        match=' OR '.join('"'+w+'"' for w in words[:15])
        with self.connect() as db:
            rows=db.execute('SELECT f.data,p.data FROM evidence_search s JOIN facts f ON f.id=s.fact_id JOIN papers p ON p.id=f.paper_id WHERE evidence_search MATCH ? ORDER BY rank LIMIT ?',(match,limit)).fetchall()
        results=[]
        for f,p in rows:
            fact,paper=json.loads(f),json.loads(p)
            # Return original evidence and flag integrity instead of answering from memory.
            path=scoped_file(paper['full_text_path'],self.root)
            with self.connect() as db:
                cases=[r[0] for r in db.execute('SELECT case_id FROM result_facts WHERE fact_id=?',(fact['fact_id'],))]
            integrity=digest(path)==paper['sha256']
            if paper.get('extracted_text_path'):
                integrity=integrity and digest(scoped_file(paper['extracted_text_path'],self.root))==paper['extracted_text_sha256']
            results.append({'fact':fact,'paper':paper,'source_integrity_verified':integrity,'supporting_cases':cases,'claim_scope':'Published system only; no target-material promotion'})
        return results

    def reserve_search(self, query: str, source: str, budget: int = 3):
        if source not in {'crossref','openalex','existing_library'} or not 1<=budget<=5:raise ValueError('Approved source and bounded budget required')
        normalized=' '.join(query.casefold().split())
        if not 5<=len(normalized)<=300:raise ValueError('Bounded scientific query required')
        key=hashlib.sha256((source+'\n'+normalized).encode()).hexdigest()
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('SELECT 1 FROM searches WHERE id=?',(key,)).fetchone():return False
            if db.execute('SELECT count(*) FROM searches WHERE source=?',(source,)).fetchone()[0]>=budget:raise RuntimeError('Search budget exhausted; human review required')
            db.execute('INSERT INTO searches(id,query,source,state) VALUES(?,?,?,?)',(key,normalized,source,'RESERVED'))
        return True

    def reserve_job(self, request_id: str, inputs: dict, prefect_run: str):
        UUID(request_id);UUID(prefect_run)
        key=hashlib.sha256(canonical(inputs).encode()).hexdigest()
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT id,digest,state,result FROM jobs WHERE id=?',(request_id,)).fetchone()
            if row and row[1]!=key:raise ValueError('Request identity reused with changed inputs')
            if not row:row=db.execute('SELECT id,digest,state,result FROM jobs WHERE digest=?',(key,)).fetchone()
            if row:
                if row[0]==request_id and row[1]!=key:raise ValueError('Request identity reused with changed inputs')
                if row[2]!='COMPLETED':raise RuntimeError('Existing attempt requires reconciliation; never replay a running/failed job')
                result=json.loads(row[3]);manifest=result.get('artifacts',{})
                if not manifest:raise RuntimeError('Cached job has no durable evidence')
                for name,sha in manifest.items():
                    if digest(scoped_file(name,self.root))!=sha:raise RuntimeError('Cached result checksum mismatch')
                return result
            db.execute('INSERT INTO jobs VALUES(?,?,?,?,NULL)',(request_id,key,'RUNNING',prefect_run))
            db.execute('INSERT INTO events(job_id,state,detail) VALUES(?,?,?)',(request_id,'RUNNING',canonical({'input_sha256':key,'prefect_run':prefect_run})))
        return None

    def finish_job(self, request_id: str, state: str, result: dict):
        if state not in {'COMPLETED','FAILED','OUTCOME_UNKNOWN'}:raise ValueError('Invalid terminal state')
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('UPDATE jobs SET state=?,result=? WHERE id=? AND state=?',(state,canonical(result),request_id,'RUNNING')).rowcount!=1:raise RuntimeError('Job is not owned/running')
            db.execute('INSERT INTO events(job_id,state,detail) VALUES(?,?,?)',(request_id,state,canonical(result)))

    def record_evaluation(self, evaluation: Evaluation):
        with self.connect() as db:
            raw=canonical(evaluation.model_dump())
            old=db.execute('SELECT data FROM evaluations WHERE case_id=?',(evaluation.case_id,)).fetchone()
            if old:
                if old[0]!=raw:raise ValueError('Scientific result changed; append a new case')
                return
            db.execute('INSERT INTO evaluations VALUES(?,?)',(evaluation.case_id,raw))
            for fact_id in evaluation.evidence_ids:
                db.execute('INSERT INTO result_facts VALUES(?,?)',(evaluation.case_id,fact_id))


def stage_gate(stage: str, evidence: dict):
    """Evidence gates do not infer missing measurements from successful solvers."""
    requirements={
        'MATLAB':['papers_verified','source_fact_verified','physics_specification'],
        'STRUCTURAL':['matlab_baseline_verified','elastic_case_reviewed'],
        'CFD':['structural_numerically_verified','crack_activation_geometry_verified','finite_supply_verified','wetting_properties_verified'],
        'OPTIMIZATION':['independent_validation_passed','calibration_sufficient'],
        'FRACTURE':['failure_law_reviewed','target_failure_parameters','crack_capsule_geometry_verified'],
    }
    if stage not in requirements:raise ValueError('Unknown gated stage')
    missing=[k for k in requirements[stage] if evidence.get(k) is not True]
    return {'stage':stage,'allowed':not missing,'missing':missing}
