"""Additive immutable numerical observations in the EXISTING provenance DB.

This table is not a competing scheduler and cannot approve a material law.
"""
import json,sqlite3,hashlib
from contextlib import closing
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'research/evidence_workflow/v20261108_01/research.sqlite'
def register(record_id,prefect_id,data,db=DB):
    if data.get('physical_validation')!='NOT_ESTABLISHED' or data.get('input_evidence_status')!='ASSUMED_SYNTHETIC':raise ValueError('This adapter registers synthetic numerical observations only')
    text=json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)
    with closing(sqlite3.connect(db,timeout=15)) as c, c:
        c.execute('CREATE TABLE IF NOT EXISTS scientific_run_records(id TEXT PRIMARY KEY,prefect_run TEXT UNIQUE NOT NULL,data TEXT NOT NULL,created_utc TEXT DEFAULT CURRENT_TIMESTAMP)')
        old=c.execute('select prefect_run,data from scientific_run_records where id=?',(record_id,)).fetchone()
        if old:
            if old!=(prefect_id,text):raise ValueError('Immutable numerical observation changed; create a new version')
            return False
        c.execute('insert into scientific_run_records(id,prefect_run,data) values(?,?,?)',(record_id,prefect_id,text))
    return True
def retrieve(record_id,db=DB,root=ROOT):
    root=Path(root).resolve()
    with closing(sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True)) as c:
        row=c.execute('select prefect_run,data,created_utc from scientific_run_records where id=?',(record_id,)).fetchone()
    if not row:raise KeyError('Unknown numerical record')
    data=json.loads(row[1]);integrity=True
    for relative,expected in data['artifacts'].items():
        p=(root/relative).resolve()
        if not p.is_relative_to(root):raise ValueError('Artifact escaped research workspace')
        integrity=integrity and p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==expected
    return {'record_id':record_id,'prefect_id':row[0],'recorded_utc':row[2],'data':data,'artifacts_integrity_verified':integrity,'claim_scope':'Numerical benchmark only; original supporting artifacts returned, no experimental validation'}
