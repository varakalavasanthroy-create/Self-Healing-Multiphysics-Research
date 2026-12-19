"""Append reviewed relationships to the existing provenance DB; no promotion."""
import datetime,json,sqlite3,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(BASE))
from shc.evidence import EvidenceStore,Fact,Location,PACKAGE
from audit import sha,save
DB=PACKAGE/'research.sqlite'
def run():
    backup=BASE/'backups/provenance_before.sqlite'
    if backup.exists():raise FileExistsError('Evidence operation already reserved')
    with sqlite3.connect(DB) as src,sqlite3.connect(backup) as dst:src.backup(dst)
    store=EvidenceStore(DB)
    # This existing paper record references its immutable full-text BioC source.
    # Newly acquired PDF independently confirms these locations; both hashes retained.
    composition='UF shell / EPON862 in ethyl phenylacetate; EPON828/DETA matrix; not PMMA/DCPD'
    facts=[Fact(fact_id='MCD2019_TRIANGULAR_SUPPLY_WIDTH_REVIEW20261110',paper_id='MCDONALD2019',property_name='Ideal triangular crack width supported by published released inventory',value=2*(2.32e8*1e-18)/(2.3e-3*60e-6),unit='m',equation='width = 2 V_released / (crack_length * mouth_opening)',evidence_type='DERIVED',composition=composition,conditions='Second observed crack-growth step; length2.3mm, mouth60um, reported inventory2.32e8um3. Geometric capacity only; no bonded-area or toughness inference.',uncertainty='Approximate dimensions; source uncertainty not quantified. No confidence interval inferred.',confidence='MODERATE',location=Location(section='Results and Discussion',page='PDF5',figure_table_equation='Text below Figure4',quote='For a triangular crack of 2.3'),target_transfer='NOT_APPROVED')]
    for f in facts:store.add_fact(f)
    proof=store.retrieve('triangular crack width',limit=5)
    if not any(r['fact']['fact_id']==facts[0].fact_id and r['source_integrity_verified'] for r in proof):raise RuntimeError('Evidence retrieval did not return verified supporting fact')
    save(BASE/'literature/EVIDENCE_APPEND_RESULT.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'fact_ids':[f.fact_id for f in facts],'new_pdf_sha256':sha(BASE/'literature/McDonald2019_CWI.pdf'),'new_pdf_checked_pages':[4,5,6],'new_target_parameters_approved':0,'independent_source_page_check':'EXECUTED','query':proof,'source_reproduction_width_mm':facts[0].value*1e3,'interpretation':'Approximate source geometric calculation reproduced; not target material or mechanical healing validation'})
    print(json.dumps({'facts_added':len(facts),'retrieval_integrity':True,'width_mm':facts[0].value*1e3},indent=2))
if __name__=='__main__':run()
