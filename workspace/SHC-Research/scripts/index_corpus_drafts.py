"""Import only exact-source excerpt candidates into the EXISTING evidence DB.

No inferred numerical value, equation, material law or approval is imported.
"""
from contextlib import closing
import csv,json,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import file_hash
BASE=ROOT/'research/literature/v20261108_corpus_01'
OUT=ROOT/'research/literature/v20261109_master_01'

def verified_candidates(member,chunk,text):
    if chunk.get('status')!='NEEDS_REVIEW':return []
    if chunk['pin']['source_sha256']!=member['derivative_sha256']:raise ValueError('Source identity mismatch')
    result=[]
    for e in chunk['draft']['verified_excerpts']:
        start,end=e['start_character'],e['end_character']
        if text[start:end]!=e['quote']:raise ValueError('Excerpt no longer matches immutable source')
        result.append({'doc_id':member['doc_id'],'f_id':member['f_id'],'source_document_id':member['derivative_document_id'],
          'source_path':member['derivative_path'],'source_sha256':member['derivative_sha256'],'line':text[:start].count('\n')+1,
          'start_character':start,'end_character':end,'quote':e['quote'],'topic':e['topic'],
          'source_page':'UNVERIFIED_DERIVATIVE_LOCATION_ONLY','evidence_class':'EXACT_TEXT_MATCH_ONLY',
          'value':None,'unit':'UNKNOWN','target_transfer':'NOT_APPROVED','scientific_status':'NEEDS_REVIEW'})
    return result

def run():
    manifest=json.loads((BASE/'local_drafts_v2/input_manifest.json').read_text())
    for p,sha in manifest['source_hashes'].items():
        if file_hash(ROOT/p)!=sha:raise RuntimeError('Executed reviewer source changed; no silent import')
    members=list(csv.DictReader((BASE/'paper_manifest.csv').open(encoding='utf-8-sig')))
    candidates=[];papers=[]
    for m in members:
        directory=BASE/'local_drafts_v2'/m['doc_id'];status=directory/'status.json'
        if not status.exists():continue
        state=json.loads(status.read_text())
        if state['status']!='NEEDS_REVIEW':continue
        source=ROOT/m['derivative_path']
        if file_hash(source)!=m['derivative_sha256']:raise RuntimeError('Original derivative changed')
        text=source.read_text(encoding='utf-8-sig');cards=[]
        for p in sorted(directory.glob('chunk-*.json')):
            chunk=json.loads(p.read_text());cards.extend(verified_candidates(m,chunk,text))
        candidates+=cards;papers.append({'doc_id':m['doc_id'],'f_id':m['f_id'],'title':m['title'],'chunks':state['chunks_total'],'exact_excerpt_candidates':len(cards),'status':'NEEDS_REVIEW'})
    with closing(sqlite3.connect(ROOT/'research/evidence_workflow/v20261108_01/research.sqlite')) as db:
        db.executescript('''CREATE TABLE IF NOT EXISTS literature_excerpt_candidates(id TEXT PRIMARY KEY,data TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS literature_excerpts_no_update BEFORE UPDATE ON literature_excerpt_candidates BEGIN SELECT RAISE(ABORT,'immutable excerpt'); END;
        CREATE TRIGGER IF NOT EXISTS literature_excerpts_no_delete BEFORE DELETE ON literature_excerpt_candidates BEGIN SELECT RAISE(ABORT,'immutable excerpt'); END;''')
        for r in candidates:
            ident=r['source_sha256']+':'+str(r['start_character'])+':'+str(r['end_character'])
            serialized=json.dumps(r,sort_keys=True,ensure_ascii=False)
            old=db.execute('SELECT data FROM literature_excerpt_candidates WHERE id=?',(ident,)).fetchone()
            if old and old[0]!=serialized:raise RuntimeError('Candidate identity conflict')
            db.execute('INSERT OR IGNORE INTO literature_excerpt_candidates VALUES(?,?)',(ident,serialized))
        db.commit();assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    report={'execution_id':'master14_20261109','papers_with_complete_text_drafts':len(papers),'excerpt_candidates':len(candidates),
            'approved_target_values':0,'scientific_status':'NEEDS_REVIEW','papers':papers}
    target=OUT/f'EXCERPT_IMPORT_{len(papers):02d}_PAPERS.json'
    if target.exists():raise RuntimeError('Preserve earlier import report; use a new version')
    target.write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='papers'}))

if __name__=='__main__':run()
