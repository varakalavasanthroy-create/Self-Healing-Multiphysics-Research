"""Bounded local evidence retrieval, schema generation and immutable import."""
import argparse
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from shc.evidence import PACKAGE, EvidenceBundle, EvidenceStore, Fact, Handoff, Evaluation


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['import','retrieve','schemas'])
    p.add_argument('--query');a=p.parse_args()
    if a.action=='schemas':
        for name,model in [('PAPER_EVIDENCE_SCHEMA.json',EvidenceBundle),('MATERIAL_DATABASE_SCHEMA.json',Fact),
                           ('AGENT_HANDOFF_SCHEMA.json',Handoff),('VALIDATION_RESULT_SCHEMA.json',Evaluation)]:
            (PACKAGE/name).write_text(json.dumps(model.model_json_schema(),indent=2),encoding='utf-8')
        print('Generated strict schemas from executable contracts.');return
    db=EvidenceStore(PACKAGE/'research.sqlite')
    if a.action=='import':
        bundle=EvidenceBundle.model_validate_json((PACKAGE/'sources/accepted_evidence.json').read_text(encoding='utf-8'))
        for paper in bundle.papers:db.add_paper(paper)
        for fact in bundle.facts:db.add_fact(fact)
        print(json.dumps({'papers':len(bundle.papers),'facts':len(bundle.facts),'status':'IMPORTED_WITH_SOURCE_CHECKSUM_AND_QUOTE_CHECKS'}))
    else:
        if not a.query:p.error('--query required')
        print(json.dumps(db.retrieve(a.query),indent=2,ensure_ascii=False))


if __name__=='__main__':main()
