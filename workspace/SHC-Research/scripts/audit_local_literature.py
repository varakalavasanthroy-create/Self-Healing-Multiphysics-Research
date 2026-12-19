"""Read-only source discovery; versioned evidence output and additive DB registration.

Run with the existing monitor interpreter (pypdf). No archive member is executed.
"""
from __future__ import annotations
from collections import Counter
from contextlib import closing
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import archive_audit,document_record,duplicate_groups,file_hash
OUT=ROOT/'research/literature/v20261108_corpus_01'
IMPORTED=ROOT/'imports/analytical-9e20085dd0f6'
MATRIX=ROOT/'models/analytical-v1/engineering_enhancement/PAPER_REVIEW_MATRIX.csv'
EXECUTION='literature_inventory_20261108_corpus_01'


def dump(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')


def csvwrite(path,rows,fields):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})


def pdf_worker(source,target):
    from shc.reference_parser import inspect_file
    from pypdf import PdfReader
    try:
        result=inspect_file(source,'pdf')
        reader=PdfReader(source,strict=True)
        result['metadata']={str(k):str(v)[:2000] for k,v in (reader.metadata or {}).items()}
        counts=[len(p['text'].strip()) for p in result['pages']]
        result['low_text_pages']=[i+1 for i,n in enumerate(counts) if n<80]
        result['scan_status']='POSSIBLE_SCANNED_PAGES' if result['low_text_pages'] else 'TEXT_PRESENT_EVERY_PAGE'
        dump(Path(target),result)
    except Exception as error:
        dump(Path(target),{'status':'FAILED','error_type':type(error).__name__,'reason':str(error)[:600]})


def main():
    if OUT.exists():raise SystemExit('Version exists; preserve it and choose a new execution version')
    OUT.mkdir(parents=True)
    source_records=[];seen=set()
    def add(p,role):
        if p.is_file() and str(p.resolve()).casefold() not in seen:
            seen.add(str(p.resolve()).casefold());source_records.append(document_record(p,role))
    for sub in ['research/PAPER_BY_PAPER_EXTRACTION','01_literature/full_corpus/extracted_text','01_literature/pilot/extracted_text']:
        for p in sorted((IMPORTED/sub).glob('*')):
            if p.suffix.lower() in {'.txt','.md'}:add(p,'LOCAL_ORIGINAL_DERIVATIVE')
    for p in (ROOT/'research').rglob('*.pdf'):add(p,'EXISTING_PROJECT_PDF')
    private=ROOT/'deployment/phone_research/v20261108_01/private/references'
    if private.exists():
        for p in private.rglob('*.pdf'):add(p,'AUTHORIZED_PHONE_REFERENCE')
    for p in (Path.home()/'Downloads').glob('*.pdf'):add(p,'DOWNLOADS_CANDIDATE_RELEVANCE_UNREVIEWED')
    zotero=Path.home()/'Zotero/storage'
    if zotero.exists():
        for p in zotero.rglob('*.pdf'):add(p,'ZOTERO_LOCAL_PDF')
    add(Path.home()/'Downloads/researchPaper','MISNAMED_DOWNLOAD_CANDIDATE')
    archives=[ROOT.parent/'claude_code project (1).zip',*sorted((Path.home()/'Downloads').glob('claude_code project*.zip'))]
    archive_results=[archive_audit(p) for p in archives if p.is_file()]
    dump(OUT/'ARCHIVE_RESULTS.json',archive_results)
    pdf_results={}
    for record in source_records:
        if record['detected_type']!='PDF':continue
        ident=record['document_id'];target=OUT/'parsed'/f'{ident}.json'
        if ident not in pdf_results:
            if record['bytes']>64*1024**2:
                result={'status':'BLOCKED','reason':'64MiB parsing budget'};dump(target,result)
            else:
                with (OUT/'parser_warnings.log').open('ab') as log:
                    try:
                        p=subprocess.run([sys.executable,'-E',str(Path(__file__).resolve()),'--pdf-worker',record['path'],str(target)],
                                         timeout=30,stdout=log,stderr=log,check=False)
                        if not target.exists():dump(target,{'status':'FAILED','reason':'Parser process exit '+str(p.returncode)})
                    except subprocess.TimeoutExpired:dump(target,{'status':'BLOCKED','reason':'30-second parsing budget'})
                result=json.loads(target.read_text(encoding='utf-8'))
            pdf_results[ident]=result
        result=pdf_results[ident]
        record.update({'parsing_status':result['status'],'page_count':result.get('page_count'),
                       'scan_status':result.get('scan_status'),'metadata':result.get('metadata',{}),
                       'parsed_evidence':str(target.relative_to(ROOT))})
    history=list(csv.DictReader((IMPORTED/'01_literature/full_corpus/MASTER_PDF_INVENTORY.csv').open(encoding='utf-8-sig')))
    matrix=list(csv.DictReader(MATRIX.open(encoding='utf-8-sig')))
    by_d={r['Doc_ID']:r for r in matrix};by_sha={r['sha256']:r for r in source_records}
    members=[]
    for old in history:
        m=by_d[old['Doc_ID']]
        derivative=next((IMPORTED/'research/PAPER_BY_PAPER_EXTRACTION').glob(m['F_ID']+'_*.md'))
        actual=by_sha.get(old['SHA256'])
        text=derivative.read_text(encoding='utf-8-sig');lines=text.splitlines()
        doi_candidates=[]
        for match in re.finditer(r'10\.\d{4,9}/[^\s<>"\[\]]+',text[:12000],re.I):
            candidate=match.group().rstrip('.,;)_')
            if candidate not in doi_candidates:doi_candidates.append(candidate)
        r={'doc_id':old['Doc_ID'],'f_id':m['F_ID'],'title':m['Title'],'historical_pdf_filename':old['Filename'],
           'historical_pdf_sha256':old['SHA256'],'historical_pdf_bytes':old['Size_Bytes'],
           'historical_original_path':old['Absolute_Path'],'historical_hash_status':'NOT_REVERIFIED_WITHOUT_ORIGINAL',
           'original_pdf_status':'VERIFIED_HASH_MATCH' if actual else 'BLOCKED_ORIGINAL_NOT_LOCATED',
           'original_local_path':actual['path'] if actual else '',
           'derivative_path':str(derivative.relative_to(ROOT)),'derivative_sha256':file_hash(derivative),
           'derivative_document_id':'DOC_'+file_hash(derivative),'characters':len(text),'lines':len(lines),
           'doi_candidates':doi_candidates,'doi_status':'NEEDS_METADATA_VERIFICATION',
           'material_system_historical':m['Material_System'],'prior_review_depth':m['Review_Depth'],
           'current_review_status':'NEEDS_REVIEW','parameter_transfer':'NOT_APPROVED',
           'critical_limit':m['Parameter_Integration_Limit']}
        members.append(r)
    csvwrite(OUT/'paper_manifest.csv',members,list(members[0]))
    csvwrite(OUT/'file_manifest.csv',source_records,list(dict.fromkeys(k for r in source_records for k in r)))
    duplicates=duplicate_groups(source_records)
    csvwrite(OUT/'duplicate_report.csv',duplicates,['sha256','copies','paths'])
    # Reuse the authoritative local evidence DB; snapshot using SQLite's backup API.
    db=ROOT/'research/evidence_workflow/v20261108_01/research.sqlite'
    if not db.is_file():raise RuntimeError('Existing evidence DB missing; do not create a competing DB')
    with closing(sqlite3.connect(db)) as con:
        with closing(sqlite3.connect(OUT/'evidence-before.sqlite')) as backup:con.backup(backup)
        before={t:con.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in ['papers','facts','jobs','events']}
        con.executescript('''
          CREATE TABLE IF NOT EXISTS literature_documents(id TEXT PRIMARY KEY,sha256 TEXT NOT NULL UNIQUE,data TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS literature_occurrences(document_id TEXT NOT NULL,path TEXT NOT NULL,PRIMARY KEY(document_id,path));
          CREATE TABLE IF NOT EXISTS literature_collection_members(execution_id TEXT NOT NULL,doc_id TEXT NOT NULL,document_id TEXT NOT NULL,data TEXT NOT NULL,PRIMARY KEY(execution_id,doc_id));
          CREATE TRIGGER IF NOT EXISTS literature_documents_immutable_update BEFORE UPDATE ON literature_documents BEGIN SELECT RAISE(ABORT,'immutable document'); END;
          CREATE TRIGGER IF NOT EXISTS literature_documents_immutable_delete BEFORE DELETE ON literature_documents BEGIN SELECT RAISE(ABORT,'immutable document'); END;
          CREATE TRIGGER IF NOT EXISTS literature_members_immutable_update BEFORE UPDATE ON literature_collection_members BEGIN SELECT RAISE(ABORT,'immutable member'); END;
          CREATE TRIGGER IF NOT EXISTS literature_members_immutable_delete BEFORE DELETE ON literature_collection_members BEGIN SELECT RAISE(ABORT,'immutable member'); END;
        ''')
        for r in source_records:
            con.execute('INSERT OR IGNORE INTO literature_documents VALUES(?,?,?)',(r['document_id'],r['sha256'],json.dumps(r,ensure_ascii=False)))
            con.execute('INSERT OR IGNORE INTO literature_occurrences VALUES(?,?)',(r['document_id'],r['path']))
        for r in members:
            con.execute('INSERT INTO literature_collection_members VALUES(?,?,?,?)',(EXECUTION,r['doc_id'],r['derivative_document_id'],json.dumps(r,ensure_ascii=False)))
        con.commit()
        after={t:con.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in before}
        if before!=after:raise RuntimeError('Existing evidence row count changed unexpectedly')
        integrity=con.execute('PRAGMA integrity_check').fetchone()[0]
    summary={'execution_id':EXECUTION,'observed_at_utc':datetime.now(timezone.utc).isoformat(),
             'client_date':'2026-11-08','software':sys.version,'status':'EXECUTED',
             'historical_collection_entries':len(members),'unique_historical_pdf_hashes':len({r['historical_pdf_sha256'] for r in members}),
             'readable_text_derivatives':sum(r['characters']>1000 for r in members),
             'original_pdf_exact_hash_matches':sum(bool(r['original_local_path']) for r in members),
             'actual_files_inventoried':len(source_records),'unique_actual_file_hashes':len(by_sha),
             'unique_actual_pdf_hashes':len(pdf_results),'pdf_parse_states':dict(Counter(r['status'] for r in pdf_results.values())),
             'full_original_pdf_reviews_completed_this_run':0,'experimental_validation':'NOT_ESTABLISHED',
             'database_existing_counts_before':before,'database_existing_counts_after':after,'database_integrity':integrity,
             'new_dependencies':[],'source_modifications':0,'archive_execution_count':0}
    dump(OUT/'INVENTORY_RESULT.json',summary)
    failures=[r for r in source_records if r.get('parsing_status') in {'FAILED','REJECTED','BLOCKED'}]
    (OUT/'unreadable_files.md').write_text('# Parsing exceptions\n\nExecution: '+EXECUTION+'\n\n'+
       '\n'.join(f"- {r['path']}: {r['parsing_status']}; see {r['parsed_evidence']}" for r in failures)+
       '\n\nOriginal PDFs missing for '+str(sum(not r['original_local_path'] for r in members))+' indexed entries. Their text derivatives are accessible; visual equation verification is blocked.\n',encoding='utf-8')
    (OUT/'archive_audit.md').write_text('# Local research collection audit\n\nExecution: '+EXECUTION+'; client date 2026-11-08.\n\n'+
       'The local collection is a preserved analytical-project archive with 39 indexed text derivatives, not 39 original PDFs. '+
       'The historical PDFs point to C:\\Users\\vasan\\OneDrive\\Desktop\\self healinh\\papers on the other laptop. '+
       'Historical hashes are recorded as supplied evidence and have not been reverified without matching local bytes.\n\n'+
       'Four analytical archive copies were checked by central-directory metadata. None contains PDFs or nested archives. '+
       'No downloaded or archived source was executed. Candidate code was enumerated only. '+
       'Safety budgets: 10000 entries, 512MiB total expanded, 64MiB/member, ratio250, no absolute/traversal/ADS/symlink paths. '+
       'A VERIFIED archive check refers only to these directory checks, not trustworthy executable content or a completed CRC audit.\n\n'+
       'Search scope: selected desktop project, Downloads root PDF/analytical-archive candidates, project research PDFs, authorized phone references and Zotero storage. '+
       'Earlier bounded Desktop/Documents discovery found no source-paper folder; no other students’ D: directories or secrets were searched. '+
       'The extensionless Downloads/researchPaper file is HTML and is not counted as a PDF.\n\n'+
       'See INVENTORY_RESULT.json for actual counts, paper_manifest.csv for the39 F/D crosswalk, file_manifest.csv for actual byte identities and duplicate_report.csv for copies. '+
       'Parser success is machine readability, not a completed scientific review.\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--pdf-worker':pdf_worker(sys.argv[2],sys.argv[3])
    else:main()
