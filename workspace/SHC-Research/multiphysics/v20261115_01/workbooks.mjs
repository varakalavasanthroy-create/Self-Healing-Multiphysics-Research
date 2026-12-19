import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const base=new URL('./project/',import.meta.url);
const dir=new URL('01_case_registry/cases/',base);
const names=(await fs.readdir(dir)).filter(x=>x.endsWith('.json')).sort();
const records=await Promise.all(names.map(n=>fs.readFile(new URL(n,dir),'utf8').then(JSON.parse)));
const output=new URL('./outputs/lit_multiphysics_20261115/',import.meta.url);await fs.mkdir(output,{recursive:true});
const specs=[
 ['MASTER_GEOMETRY_CRACK_MODE_MATRIX',['Case ID','Capsule definition hash','Legacy crack','New crack','Loading','Applicability','Source record'],c=>[c.case_id,c.capsule_definition_hash,c.capsule.crack,['straight','zigzag','curved','random','branched'][Number(c.case_id.slice(5,7))-1],c.case_id.slice(-2),'PENDING intersection and fracture-interface audit',`project/01_case_registry/cases/${c.case_id}.json`]],
 ['COMPLETE_VERIFICATION_VALIDATION_MATRIX',['Case ID','MATLAB','Mechanical','Fluent','Geometry transfer','Mesh convergence','Time convergence','MATLAB-Mechanical','MATLAB-Fluent','Experimental validation','Final classification','Required correction'],c=>[c.case_id,'Geometry ROM executed; structural fields unsupported',c.mechanical,c.fluent,'NOT EXECUTED','NOT ESTABLISHED','NOT ESTABLISHED','NOT COMPARABLE','NOT COMPARABLE','PENDING EXPERIMENTAL EVIDENCE','PENDING','Verify geometry, BCs, fracture interfaces and aperture; target damage/wetting calibration missing']],
 ['RUN_STATUS_AND_FAILURE_REGISTER',['Case ID','Geometry ROM','Structural solve','CFD solve','Failure class','Reason','Next action'],c=>[c.case_id,'EXECUTED geometry only','NOT EXECUTED','NOT EXECUTED','BLOCKED_PREREQUISITE','No verified per-case structural/aperture result','Complete Stage1 case benchmark and geometry gates']]
];
for(const [name,headers,row] of specs){
 const w=Workbook.create();const s=w.worksheets.add('Summary');const d=w.worksheets.add('Cases');
 s.getRange('A1:B8').values=[['Research case registry','2026-11-15'],['Candidate count',240],['Production Mechanical completed',0],['Production Fluent completed',0],['Experimental validation','PENDING'],['Evidence','MATLAB execution.json; original CAD configs preserved'],['Interpretation','Benchmarks passed; all production case gates remain closed'],['Source','project/01_case_registry/cases; see ANALYSIS_AND_RUN_STATUS.md']];
 s.getRange('B2').formulas=[['=COUNTA(Cases!A2:A241)']];
 const data=[headers,...records.map(row)];d.getRangeByIndexes(0,0,data.length,headers.length).values=data;
 for(const [sheet,nr,nc] of [[s,8,2],[d,241,headers.length]]){
  sheet.showGridLines=false;const range=sheet.getRangeByIndexes(0,0,nr,nc);
  range.format.columnWidthPx=360;range.format.rowHeightPx=80;range.format.wrapText=true;
  sheet.getRangeByIndexes(0,0,1,nc).format.fill='#17324D';
  sheet.freezePanes.freezeRows(1);
 }
 s.getRange('A1:B1').format.font.color='#FFFFFF';d.getRangeByIndexes(0,0,1,headers.length).format.font.color='#FFFFFF';
 w.recalculate();
 console.log((await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:10},summary:'Formula error scan'})).ndjson);
 console.log((await w.inspect({kind:'table',range:'Summary!A1:B8',include:'values,formulas',tableMaxRows:8,tableMaxCols:2})).ndjson);
 const png=await w.render({sheetName:'Summary',range:'A1:B8',scale:1});await fs.writeFile(new URL(`${name}_summary.png`,output),new Uint8Array(await png.arrayBuffer()));
 const sample=await w.render({sheetName:'Cases',range:'A1:D5',scale:1});await fs.writeFile(new URL(`${name}_cases.png`,output),new Uint8Array(await sample.arrayBuffer()));
 await (await SpreadsheetFile.exportXlsx(w)).save(new URL(`${name}.xlsx`,output).pathname.replace(/^\//,''));
}
