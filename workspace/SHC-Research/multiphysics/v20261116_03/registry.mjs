import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const rows=JSON.parse(await fs.readFile(new URL('./REGISTRY_DATA.json',import.meta.url),'utf8'));const keys=Object.keys(rows[0]);
const w=Workbook.create();const s=w.worksheets.add('Summary');const d=w.worksheets.add('Cases');
s.getRange('A1:B7').values=[['Audited scientific status','v20261116_03'],['Candidates',240],['Distinct IDs with conditional solves',4],['Fracture admitted',0],['Release CFD admitted',0],['Experimental validation','PENDING'],['Source','CORRECTED_240_CASE_REGISTRY.csv; all prior files retained']];s.getRange('B2').formulas=[['=COUNTA(Cases!A2:A241)']];
d.getRangeByIndexes(0,0,241,keys.length).values=[keys,...rows.map(r=>keys.map(k=>r[k]))];
for(const [sheet,n,nc] of [[s,7,2],[d,241,keys.length]]){sheet.showGridLines=false;const r=sheet.getRangeByIndexes(0,0,n,nc);r.format.columnWidthPx=330;r.format.rowHeightPx=85;r.format.wrapText=true;sheet.getRangeByIndexes(0,0,1,nc).format.fill='#17324D';sheet.getRangeByIndexes(0,0,1,nc).format.font.color='#FFFFFF';sheet.freezePanes.freezeRows(1);}
w.recalculate();console.log((await w.inspect({kind:'table',range:'Summary!A1:B7',include:'values,formulas',tableMaxRows:7,tableMaxCols:2})).ndjson);
for(const name of ['Summary','Cases']){const blob=await w.render({sheetName:name,range:name==='Summary'?'A1:B7':'A1:D5',scale:1});await fs.writeFile(new URL(`./${name}.png`,import.meta.url),new Uint8Array(await blob.arrayBuffer()));}
await(await SpreadsheetFile.exportXlsx(w)).save(new URL('./CORRECTED_240_CASE_REGISTRY.xlsx',import.meta.url).pathname.replace(/^\//,''));
