"""Read-only research inventory and evidence preservation for manuscript authoring."""
import csv,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'SELF_HEALING_RESEARCH_PAPER'
WORK=ROOT/'SHC-Research'
def main():
    rows=[];selected=[]
    exclusions={'.git','.venv','.venv-runtime','.venv-monitor','.venv-coordinator','node_modules','backups'}
    targets={'ANALYSIS_AND_RUN_STATUS.md','STRUCTURAL_EXECUTION.json','CFD01_L0_A07_FINAL_DIAGNOSTIC_REPORT.md','STAGE7_pde_convergence.csv','STAGE7_pde_comparison.csv','FEA_PDE_TOOLBOX_CROSSCHECK.md','all_cases.json'}
    for p in WORK.rglob('*'):
        if not p.is_file() or any(x in exclusions for x in p.relative_to(WORK).parts):continue
        if p.suffix.lower() not in {'.csv','.json','.md','.pdf','.mat','.m','.h5','.rst','.bib','.xlsx','.wbpj','.tex'}:continue
        rel=str(p.relative_to(ROOT)); size=p.stat().st_size
        row={'source':rel,'bytes':size,'evidence_class':'UNASSESSED','sha256':'','claim_scope':'Inventory only; requires semantic review'}
        if p.name in targets:
            row['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
            row['evidence_class']='D' if p.name=='all_cases.json' else 'B'
            row['claim_scope']='Source preserved; classification provisional pending claim-level review'
            dest=OUT/'source_data'/p.relative_to(WORK);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
            if size<60000 and p.suffix in {'.md','.json','.csv'}:selected.append('### '+rel+'\n'+p.read_text(encoding='utf8',errors='replace'))
        rows.append(row)
    OUT.mkdir(exist_ok=True)
    with (OUT/'evidence_ledger.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (OUT/'source_data/selected_evidence.txt').write_text('\n\n'.join(selected),encoding='utf8')
    print(json.dumps({'inventory_records':len(rows),'selected_sources':len(selected)}))
if __name__=='__main__':main()
