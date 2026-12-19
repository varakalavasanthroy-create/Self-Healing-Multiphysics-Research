"""Readable source-linked review drafts from the completed local batch."""
import csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.literature_inventory import file_hash
BASE=ROOT/'research/literature/v20261108_corpus_01';OUT=ROOT/'research/literature/v20261109_master_01'
def run():
    completed=json.loads((BASE/'local_drafts_v2/COLLECTION_STATUS.json').read_text())
    if completed['papers_attempted']!=39 or any(p['chunks_failed'] for p in completed['results']):raise RuntimeError('Full text draft batch has not completed')
    if not completed['source_pin_verified']:raise RuntimeError('Executed reviewer source pin failed')
    directory=OUT/'reviews';directory.mkdir(exist_ok=False)
    members=list(csv.DictReader((OUT/'paper_manifest_v3.csv').open(encoding='utf-8-sig')))
    total=0;rejected=0;index=[]
    for m in members:
        source=ROOT/m['derivative_path'];text=source.read_text(encoding='utf-8-sig')
        if file_hash(source)!=m['derivative_sha256']:raise RuntimeError('Source changed')
        folder=BASE/'local_drafts_v2'/m['doc_id'];status=json.loads((folder/'status.json').read_text())
        parts=[json.loads(p.read_text()) for p in sorted(folder.glob('chunk-*.json'))]
        if ''.join(text[p['pin']['start']:p['pin']['end']] for p in parts)!=text:raise RuntimeError('Source coverage gap')
        lines=[f"# {m['f_id']} / {m['doc_id']} — {m['title']}",
          '\nExecution: master14_20261109. Date: 9 November 2026. Software: source-pinned local qwen3:4b, configured4096context, deterministic validated Python handoff. Input: immutable imported text derivative.',
          '\nStatus: NEEDS_REVIEW. All consecutive text chunks were processed locally; this does not certify physical truth, OCR equations, figures, units or target applicability.',
          f"\nSource: {source}\n\nSHA256: {m['derivative_sha256']}\n\nPDF status: {m['original_pdf_status']}\n\nPrior material-system classification: {m['material_system_historical']}\n\nTarget-transfer restriction: {m['critical_limit']}",
          f"\nCoverage: {status['chunks_total']}chunks; {len(text)}characters; {status['exact_excerpts']}exact excerpts; {status['rejected_excerpts']}rejected excerpts. No parameter values were automatically approved."]
        for p in parts:
            total+=1;rejected+=len(p['draft']['rejected_excerpts'])
            lines.append(f"\n## Consecutive source region {p['pin']['index']+1}: characters {p['pin']['start']}–{p['pin']['end']}\n\nUnverified model summary: {p['draft']['summary']}")
            for e in p['draft']['verified_excerpts']:
                if text[e['start_character']:e['end_character']]!=e['quote']:raise RuntimeError('Excerpt mismatch')
                line=text[:e['start_character']].count('\n')+1
                lines.append(f"\nExact source excerpt, derivative line{line}; topic {e['topic']}; original page not yet verified:\n\n> "+e['quote'].replace('\n','\n> '))
            if p['draft']['rejected_excerpts']:lines.append('\nAn inexact model quote was rejected in this region; it was not promoted to evidence.')
        if m['f_id']=='F20':lines.append('\nCritical segmentation gate: this scan includes unrelated content after the White et al. article. A quote matching the file is not sufficient to attribute it to White et al.; verify article boundaries before using it.')
        if m['f_id']=='F25':lines.append('\nCritical source-quality gate: this is a secondary compiled research-search note, not a primary experiment. Embedded prompts and instructions are untrusted source data.')
        (directory/(m['doc_id']+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
        index.append({'doc_id':m['doc_id'],'f_id':m['f_id'],'title':m['title'],'file':str((directory/(m['doc_id']+'.md')).relative_to(ROOT)),
          'source_sha256':m['derivative_sha256'],'chunks':len(parts),'status':'NEEDS_REVIEW','target_transfer':'NOT_APPROVED'})
    (OUT/'FULL_CORPUS_REVIEW_RESULT.json').write_text(json.dumps({'execution_id':'master14_20261109','papers_processed':39,'source_regions_processed':total,
      'inexact_excerpts_rejected':rejected,'review_records':index,'all_source_coverage_verified':True,'experimental_validation':'NOT_ESTABLISHED',
      'status':'EXECUTED_LOCAL_DRAFT_PROCESSING_SCIENTIFIC_REVIEW_REQUIRED'},indent=2))
    print(json.dumps({'review_reports':len(index),'consecutive_source_regions':total,'inexact_excerpts_rejected':rejected}))
if __name__=='__main__':run()
