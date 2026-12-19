from pathlib import Path
import ast, csv, json, re
import openpyxl
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analysis'
sources=list(csv.DictReader((OUT/'source_inventory.csv').open(encoding='utf-8-sig')))
csv_checks=[]; python_checks=[]; text_index=[]; books=[]
for source in sources:
    p=ROOT/source['Path']
    if p.suffix in ('.md','.txt','.py','.m','.csv'):
        t=p.read_text(encoding='utf-8-sig',errors='replace')
        text_index.append({'Path':source['Path'],'lines':len(t.splitlines()),'characters':len(t),'headings':[s for s in t.splitlines() if s.startswith('#')][:20]})
    if p.suffix=='.csv':
        rows=list(csv.reader(p.open(encoding='utf-8-sig',newline='')))
        expected=len(rows[0]) if rows else 0
        bad=[{'line':i+1,'fields':len(r)} for i,r in enumerate(rows[1:],start=1) if r and len(r)!=expected]
        csv_checks.append({'Path':source['Path'],'rows':max(0,len(rows)-1),'columns':expected,'header':rows[0] if rows else [],'malformed':bad})
    if p.suffix=='.py':
        try: ast.parse(t); result='syntax valid'
        except SyntaxError as e: result=f'SyntaxError line {e.lineno}: {e.msg}'
        python_checks.append({'Path':source['Path'],'result':result})
    if p.suffix=='.xlsx':
        wb=openpyxl.load_workbook(p,read_only=True,data_only=False)
        books.append({'Path':source['Path'],'sheets':[{'name':ws.title,'rows':ws.max_row,'columns':ws.max_column,'values':[list(row) for row in ws.iter_rows(values_only=True)]} for ws in wb]})
        wb.close()
(OUT/'csv_checks.json').write_text(json.dumps(csv_checks,indent=2),encoding='utf-8')
(OUT/'text_index.json').write_text(json.dumps(text_index,indent=2),encoding='utf-8')
(OUT/'workbook_contents.json').write_text(json.dumps(books,indent=2,default=str,ensure_ascii=False),encoding='utf-8')
(OUT/'python_checks.json').write_text(json.dumps(python_checks,indent=2),encoding='utf-8')
print(json.dumps({'csv_files':len(csv_checks),'csv_malformed':[c for c in csv_checks if c['malformed']],'empty_csv':[c['Path'] for c in csv_checks if not c['rows']],'python':python_checks,'workbooks':[{'Path':b['Path'],'sheets':[{k:s[k] for k in ('name','rows','columns')} for s in b['sheets']]} for b in books]},indent=2))
