import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const here=path.dirname(fileURLToPath(import.meta.url));
const load=async f=>JSON.parse(await fs.readFile(path.join(here,f),'utf8'));
const native16=await load('G01_COMPOSITE16_NATIVE_READBACK.json');
const native64=await load('G01_COMPOSITE64_NATIVE_READBACK.json');
const matlab=await load('matlab/MATLAB_COMPOSITE_TRACE.json');
const python=await load('verification/COMPOSITE_TRACE_ALGEBRA.json');
const admission=await load('STAGE7_ADMISSION.json');
const stages=await load('FOURTEEN_STAGE_STATUS.json');
const wb=Workbook.create();
const names=['Comparison','Native states','MATLAB Python','14 stages'];
for(const name of names) wb.worksheets.add(name);
function sheet(name,title,lastcol,lastrow){
 const s=wb.worksheets.getItem(name);
 s.showGridLines=false;
 s.getRange(`B2:${lastcol}${lastrow}`).format.font={name:'Helvetica Neue',size:10,color:'#233B50'};
 s.getRange(`B2:${lastcol}${lastrow}`).format.verticalAlignment='center';
 s.getRange(`B2:${lastcol}${lastrow}`).format.rowHeight=14;
 s.getRange('A1:A30').format.columnWidth=2.83203125;
 s.getRange('B2').values=[[title]];
 s.getRange('B2').format.font={name:'Helvetica Neue',size:14,bold:true};
 s.getRange(`B2:${lastcol}2`).format.borders={bottom:{style:'thin',color:'#B8CAD5'}};
 s.getRange('B3').values=[[name]];
 return s;
}
function header(s,range){s.getRange(range).format.fill='#F2F2F2';s.getRange(range).format.font.bold=true;s.getRange(range).format.horizontalAlignment='center';}
const data=sheet('Native states','G01 native equilibrium states','K',19);
const keys=['support_separation_m','max_exact_parent_face_opening_m','max_native_gauss_opening_m',
 'native_paired_secant_cohesive_energy_J','native_solid_energy_J','cavity_absolute_pressure_Pa_conditional',
 'relative_secant_work_energy_difference','native_nonzero_raw_damage_elements'];
data.getRange('B5:K5').values=[['Children','Support (m)','Whole-face peak (m)','Sampled peak (m)',
 'Cohesive energy (J)','Solid energy (J)','Cavity absolute (Pa)','Work relative error','Damaged elements','Source']];
header(data,'B5:K5');
const raw=[];
for(const [n,j] of [[16,native16],[64,native64]]) for(const r of j.states)
 raw.push([n,...keys.map(k=>r[k]??null),`G01_COMPOSITE${n}_NATIVE_READBACK.json / state ${r.saved_set}`]);
data.getRange('B6:K15').values=raw;
data.getRange('B6:B15').format.horizontalAlignment='right';
data.getRange('C6:I15').setNumberFormat('0.000000E+00');
data.getRange('C6:J15').format.horizontalAlignment='right';
data.getRange('B5:B15').format.columnWidth=11;
data.getRange('C5:J15').format.columnWidth=22;
data.getRange('K5:K15').format.columnWidth=64;
data.getRange('B5:K5').format.wrapText=true;data.getRange('B5:K5').format.rowHeight=30;
data.freezePanes.freezeRows(5);data.freezePanes.freezeColumns(2);

const s=sheet('Comparison','G01 cohesive integration comparison at 50 nm','G',25);
s.getRange('B5').values=[['Physical Stage 7']];s.getRange('C5:G5').values=[['Calibration required',null,null,null,null]];
s.getRange('C5').format.horizontalAlignment='center';
s.getRange('B6:G6').values=[['Conditional epoxy-PMMA model. Stationary 10 nm admission retained. Original Gate 6A rejected.',null,null,null,null,null]];
s.getRange('B6:G6').format.rowHeight=20;s.getRange('B6:G6').format.wrapText=false;
s.getRange('B8:G8').values=[['Quantity','16 children','64 children','Relative difference','5% screen','Interpretation']];
header(s,'B8:G8');
const info=[['Cohesive-face opening (pm)','D',1e12,'Matched parent extrema'],
 ['Sampled opening (pm)','E',1e12,'Different sample positions'],
 ['Cohesive energy (J)','F',1,'Matched integrated energy'],
 ['Solid energy (J)','G',1,'Matched integrated energy'],
 ['Cavity absolute pressure (Pa)','H',1,'Matched cavity quantity']];
for(let i=0;i<info.length;i++){
 const r=9+i;const [label,col,scale,note]=info[i];
 s.getRange(`B${r}`).values=[[label]];
 const unitFactor=scale===1?'':`*${scale}`;
 s.getRange(`C${r}:D${r}`).formulas=[[`='Native states'!${col}10${unitFactor}`,`='Native states'!${col}15${unitFactor}`]];
 s.getRange(`E${r}`).formulas=[[`=IFERROR(ABS(C${r}-D${r})/ABS(D${r}),"n.a.")`]];
 s.getRange(`F${r}`).formulas=[[`=IF(E${r}="n.a.","n.a.",IF(E${r}<=0.05,"Within 5%","Over 5%"))`]];
 s.getRange(`G${r}`).values=[[note]];
}
s.getRange('C9:D13').setNumberFormat('0.000000E+00');
s.getRange('E9:E13').setNumberFormat('0.000%');
s.getRange('C9:F13').format.horizontalAlignment='right';
s.getRange('F9:F13').conditionalFormats.add('containsText',{text:'Over',format:{fill:'#FBE5E5',font:{color:'#9C2020'}}});
s.getRange('B16:G19').values=[
 ['Native checks, 16 children',Object.values(native16.checks).filter(Boolean).length,Object.keys(native16.checks).length,null,null,'Actual saved-state checks'],
 ['Native checks, 64 children',Object.values(native64.checks).filter(Boolean).length,Object.keys(native64.checks).length,null,null,'Actual saved-state checks'],
 ['G01 half-stiffness sensitivity','Prepared only',null,null,null,'No native comparison executed'],
 ['Physical propagation / rupture','Unqualified',null,null,null,'Target calibration remains open']];
s.getRange('B16:B19').format.columnWidth=34;s.getRange('C8:F19').format.columnWidth=22;s.getRange('G8:G19').format.columnWidth=43;
s.getRange('C16:F19').format.horizontalAlignment='right';
s.getRange('B21:G22').values=[['Integration changes do not establish structural mesh convergence or unrestricted crack-growth accuracy.',null,null,null,null,null],
 ['Native outputs and acceptance decisions are recorded in STAGE7_ADMISSION.json.',null,null,null,null,null]];
s.getRange('B21:G22').format.wrapText=false;s.getRange('B21:G22').format.rowHeight=20;

const m=sheet('MATLAB Python','Independent quadratic-trace integration verification','G',14);
m.getRange('B5:G5').values=[['Children','MATLAB error','Python error','Absolute difference','Trace rank','Scope']];header(m,'B5:G5');
m.getRange('B6:G9').values=matlab.levels.map((x,i)=>[x.child_triangles,x.max_relative_Gram_energy_operator_error,
 python.levels[i].max_relative_Gram_energy_operator_error,null,x.local_trace_rank,'Virgin scalar trace'] );
m.getRange('E6').formulas=[['=ABS(C6-D6)']];m.getRange('E6:E9').fillDown();
m.getRange('C6:D9').setNumberFormat('0.000000%');m.getRange('E6:E9').setNumberFormat('0.000E+00');
m.getRange('B5:F9').format.columnWidth=22;m.getRange('G5:G9').format.columnWidth=30;
m.getRange('B6:F9').format.horizontalAlignment='right';
m.getRange('B11:G12').values=[['MATLAB R2026a actual MCP execution. Analytical polynomial mass integral.',null,null,null,null,null],
 ['Sources: matlab/MATLAB_COMPOSITE_TRACE.json and verification/COMPOSITE_TRACE_ALGEBRA.json',null,null,null,null,null]];
m.getRange('B11:G12').format.wrapText=false;m.getRange('B11:G12').format.rowHeight=20;

const t=sheet('14 stages','Scientific status across fourteen stages','D',22);
t.getRange('B5:D5').values=[['Stage','Scientific status','Evidence']];header(t,'B5:D5');
t.getRange('B6:D19').values=Object.entries(stages.stages).map(([n,x])=>[Number(n),x.status,Array.isArray(x.evidence)?x.evidence.join('; '):x.evidence]);
t.getRange('B5:B19').format.columnWidth=9;t.getRange('C5:C19').format.columnWidth=72;t.getRange('D5:D19').format.columnWidth=110;
t.getRange('B6:B19').format.horizontalAlignment='right';
t.getRange('C6:D19').format.wrapText=true;t.getRange('C6:D19').format.rowHeight=31;
t.getRange('C6:D19').format.autofitRows();
t.freezePanes.freezeRows(5);t.freezePanes.freezeColumns(2);
wb.recalculate();
const original16=data.getRange('D10').values[0][0];
const original64=data.getRange('D15').values[0][0];
if(Math.abs(s.getRange('C9').values[0][0]-original16*1e12)>1e-9)throw Error('Unit conversion or source link failure');
data.getRange('D10').values=[[original16*1.1]];wb.recalculate();
if(Math.abs(s.getRange('C9').values[0][0]-original16*1.1e12)>1e-9)throw Error('Source change did not reach comparison');
data.getRange('D10').values=[[original16]];data.getRange('D15').values=[[0]];wb.recalculate();
if(s.getRange('E9').values[0][0]!=='n.a.'||s.getRange('F9').values[0][0]!=='n.a.')throw Error('Undefined relative rate not preserved');
data.getRange('D15').values=[[original64]];wb.recalculate();
await fs.writeFile(path.join(here,'WORKBOOK_RECALCULATION_CHECK.json'),JSON.stringify({
 status:'PASS_ARTIFACT_ENGINE',source_link_and_units:true,source_change_propagates:true,
 zero_denominator_unavailable:true,original_inputs_restored:true,native_Excel_application_used:false},null,2));
console.log((await wb.inspect({kind:'table',range:'Comparison!B8:G13',include:'values,formulas',maxChars:3200})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},maxChars:1200})).ndjson);
await fs.mkdir(path.join(here,'workbook_previews'),{recursive:true});
for(const [name,range] of [['Comparison','B2:G22'],['Native states','B2:K15'],['MATLAB Python','B2:G12'],['14 stages','B2:D19']]){
 const image=await wb.render({sheetName:name,range,scale:1,format:'png'});
 await fs.writeFile(path.join(here,'workbook_previews',name.replaceAll(' ','_')+'.png'),new Uint8Array(await image.arrayBuffer()));
}
const output=await SpreadsheetFile.exportXlsx(wb);await output.save(path.join(here,'G01_MATLAB_MECHANICAL_COMPARISON.xlsx'));
console.log(JSON.stringify({status:'EXPORTED',physicalStage7:admission.physical_Stage7_admitted}));
