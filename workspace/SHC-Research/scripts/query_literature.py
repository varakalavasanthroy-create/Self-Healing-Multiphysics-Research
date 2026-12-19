"""Read-only retrieval from the existing local provenance database; no SQL from AI."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'research/evidence_workflow/v20261108_01/research.sqlite'

def query(text):
    if not isinstance(text,str) or len(text)>160:raise ValueError('Query length exceeds160characters')
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as con:
        terms=('%'+text.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')+'%',)
        cohort='master14_20261109' if con.execute("SELECT 1 FROM literature_collection_members WHERE execution_id='master14_20261109' LIMIT 1").fetchone() else 'literature_synthesis_20261108_corpus_01'
        papers=[json.loads(r[0]) for r in con.execute("SELECT data FROM literature_collection_members WHERE execution_id=? AND data LIKE ? ESCAPE '\\' LIMIT 39",(cohort,*terms))]
        properties=[json.loads(r[0]) for r in con.execute("SELECT data FROM literature_property_candidates WHERE data LIKE ? ESCAPE '\\' LIMIT 50",terms)]
        excerpts=[]
        if con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='literature_excerpt_candidates'").fetchone():
            excerpts=[json.loads(r[0]) for r in con.execute("SELECT data FROM literature_excerpt_candidates WHERE data LIKE ? ESCAPE '\\' LIMIT 50",terms)]
    return {'papers':papers,'property_candidates':properties,'excerpt_candidates':excerpts,'target_transfer':'NOT_APPROVED',
            'scope':'Exact derivative source path/SHA/location returned; historical original hashes are not proof of a local PDF unless explicitly reverified.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('query',nargs='?',default='');a=p.parse_args()
    print(json.dumps(query(a.query),ensure_ascii=False,indent=2))
