import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const out=path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/,'$1'));
const root=path.resolve(out,'../../..');
const m=JSON.parse(await fs.readFile(path.join(out,'MANUSCRIPT_METRICS.json'),'utf8'));
const wb=Workbook.create();
const previews=[];
function sheet(name,headers,rows){
 const s=wb.worksheets.add(name);s.showGridLines=false;
 const all=[headers,...rows];s.getRangeByIndexes(0,0,all.length,headers.length).values=all;
 const r=s.getRangeByIndexes(0,0,all.length,headers.length);r.format.font.name='Arial';r.format.font.size=10;r.format.rowHeight=48;r.format.columnWidth=22;r.format.verticalAlignment='center';r.format.wrapText=true;
 const hd=s.getRangeByIndexes(0,0,1,headers.length);hd.format.fill='#173B4A';hd.format.font.color='#FFFFFF';hd.format.font.bold=true;hd.format.wrapText=true;hd.format.rowHeight=42;
 s.getRangeByIndexes(1,0,rows.length,1).format.font.bold=true;s.freezePanes.freezeRows(1);s.getRangeByIndexes(0,headers.length-1,all.length,1).format.columnWidth=56;s.getRangeByIndexes(0,headers.length-1,all.length,1).format.wrapText=true;
 return s;
}
const source='research/advanced_multiphysics/v20261109_01/matlab_after/checks.json';
const st=sheet('Structural',['Case ID','Mode','Mesh level','K active ref (Pa sqrt m)','Max K error / Kref','G ref (J/m2)','J FE (J/m2)','J error / Gref','Reaction imbalance','Evidence status','Source'],m.matlab_checks.fracture.map(r=>[r.case_name,r.family,r.mesh_level,Math.max(r.KI_reference,r.KII_reference,r.KIII_reference),r.K_max_normalized_error,r.G_reference_J_m2,r.J_FE_J_m2,null,r.reaction_balance,'ELASTIC CROSS_VERIFIED; no growth',source]));
for(let row=2;row<=m.matlab_checks.fracture.length+1;row++)st.getRange(`H${row}`).formulas=[[`=ABS(G${row}-F${row})/F${row}`]];
st.getRange('D2:D14').setNumberFormat('0.000E+00');st.getRange('E2:E14').setNumberFormat('0.0000%');st.getRange('F2:G14').setNumberFormat('0.000000');st.getRange('H2:H14').setNumberFormat('0.0000%');st.getRange('I2:I14').setNumberFormat('0.000E+00');
const cp=sheet('Intact capsule',['Mesh level','Shell elements','Displacement L2 error','Stress RMS error','Analytic core p (Pa)','FE core p (Pa)','Pressure error','Scope','Source'],m.matlab_checks.shell.capsuleComparisons.map(r=>[r.meshLevel,r.shellElements,r.displacementRelativeL2,r.stressCentroidRelativeRMS,r.analyticCoreGaugePressure_Pa,r.FECoreGaugePressure_Pa,null,'CONDITIONAL; cavitation unresolved',source]));
for(let row=2;row<=4;row++)cp.getRange(`G${row}`).formulas=[[`=ABS(F${row}-E${row})/ABS(E${row})`]];
cp.getRange('C2:D4').setNumberFormat('0.00000%');cp.getRange('G2:G4').setNumberFormat('0.00000%');cp.getRange('E2:F4').setNumberFormat('0.000000E+00');
const base=path.join(root,'MICROCAPSULE_REAL_ANSYS_SIMULATION');
const history=JSON.parse(await fs.readFile(path.join(base,'08_fluent_cases/CFD01_L0_A07/history.json'),'utf8'));
const ch=sheet('CFD saved inventory',['Step','Time (s)','Total liquid (m3)','Core liquid (m3)','Crack liquid (m3)','Other opening (m3)','Filling fraction','Equivalent length (m)','Inventory change / initial','Source'],history.map(r=>[r.step,r.physical_time_s,r.total_liquid_m3,r.capsule_liquid_m3,r.crack_liquid_m3,r.other_opening_liquid_m3,r.crack_filling_fraction,r.equivalent_crack_liquid_length_m,null,r.data_file]));
for(let row=2;row<=history.length+1;row++)ch.getRange(`I${row}`).formulas=[[`=(C${row}-$C$2)/$C$2`]];
ch.getRange(`B2:F${history.length+1}`).setNumberFormat('0.000000E+00');ch.getRange(`H2:I${history.length+1}`).setNumberFormat('0.000000E+00');ch.getRange(`G2:G${history.length+1}`).setNumberFormat('0.00000%');
const comps=[];
for(const name of ['CFD01_L0_A07','CFD01_L1_A01','CFD01_L1_A02','CFD01_L1_A04']){
 const e=JSON.parse(await fs.readFile(path.join(base,'08_fluent_cases',name,'execution.json'),'utf8'));
 const hs=JSON.parse(await fs.readFile(path.join(base,'08_fluent_cases',name,'history.json'),'utf8')).at(-1);
 comps.push([name,e.status,hs.physical_time_s,hs.crack_liquid_m3,hs.crack_filling_fraction,hs.equivalent_crack_liquid_length_m,'NOT ESTABLISHED','Prescribed rupture; no cure/recovery',`08_fluent_cases/${name}/execution.json`]);
}
const cr=sheet('CFD run status',['Run ID','Native status','Last saved time (s)','Crack liquid (m3)','Filling fraction','Equivalent length (m)','Mesh convergence','Physical scope','Source'],comps);cr.getRange('C2:F5').setNumberFormat('0.000000E+00');cr.getRange('E2:E5').setNumberFormat('0.00000%');
const fi=sheet('MATLAB finite slit',['Time (s)','Front (m)','Filled liquid (m3)','Remaining liquid (m3)','Flow (m3/s)','Volume sum (m3)','Evidence status','Source'],m.finite_fixture.map(r=>[r.time_s,r.front_m,r.filled_m3,r.remaining_m3,r.flow_m3_s,null,'EXECUTED mathematical benchmark; not CFD calibration','multiphysics/v20261115_01/project/08_results/matlab/execution.json']));
for(let row=2;row<=6;row++)fi.getRange(`F${row}`).formulas=[[`=C${row}+D${row}`]];fi.getRange('A2:F6').setNumberFormat('0.000000E+00');
sheet('Read me',['Item','Definition / actual result','Status','Source'],[
 ['Execution','paper_draft_v20261116_01; 16 Nov 2026','DRAFT','RESULT_EVIDENCE_LEDGER.csv'],
 ['Numerical versus physical','Elastic solver agreement does not establish physical healing.','EXPERIMENTAL VALIDATION NOT ESTABLISHED','MISSING_EXPERIMENTAL_VALIDATION.md'],
 ['Structural scope','Fixed radial crack, no capsule. Mixed modes one mesh each.','CROSS_VERIFIED with restrictions',source],
 ['Capsule scope','Intact bonded axisymmetric cell; core pressure about -7.317MPa.','CAVITATION / ABSOLUTE PRESSURE OPEN',source],
 ['CFD scope','Finite circular cavity with prescribed rupture and separate gas access.','DEMONSTRATION','MICROCAPSULE_REAL_ANSYS_SIMULATION'],
 ['L0 screen','1.755427um equivalent length; historical 4um screen still fails.','FAILED SCREEN','CFD01_L0_A07'],
 ['Inventory definition','Centroid versus triangle clipping changes final crack volume by -3.769%.','METRIC BIAS QUANTIFIED','FLUENT_ROOT_CAUSE_RESULTS/REGIONAL_INVENTORY_AND_PRESSURE.csv'],
 ['Native neck flux','Not present in cell exports; readback blocked by existing OS solver lock.','BLOCKED','FLUENT_ROOT_CAUSE_RESULTS/native_readback_v2/RESULT.json'],
 ['Time-step pair','Same grid, 5ns vs7.5ns: 0.150410% crack-volume difference at9us.','TWO-LEVEL SENSITIVITY ONLY','FLUENT_ROOT_CAUSE_RESULTS/MATCHED_TIME_SENSITIVITY.csv'],
 ['Source preservation','Source file SHA256 values recorded; original evidence not overwritten.','PINNED','RESULT_EVIDENCE_LEDGER.csv']
]);
wb.recalculate();
const notes=wb.worksheets.getItem('Read me');notes.getRange('B:B').format.columnWidth=65;notes.getRange('C:C').format.columnWidth=38;notes.getRange('A2:D11').format.rowHeight=64;
const check=await wb.inspect({kind:'region',sheetId:'Structural',range:'D2:I5',maxChars:2600});await fs.writeFile(path.join(out,'WORKBOOK_FORMULA_CHECK.json'),JSON.stringify(check,null,2));
for(const name of ['Structural','Intact capsule','CFD saved inventory','CFD run status','MATLAB finite slit','Read me']){
 const s=wb.worksheets.getItem(name);const vals=s.getUsedRange().values;
 if(JSON.stringify(vals).match(/#(REF!|VALUE!|DIV\/0!|NAME\?|NUM!|N\/A)/))throw Error('Formula error '+name);
 const image=await wb.render({sheetName:name,range:'A1:H12',scale:1.3,format:'png'});await fs.writeFile(path.join(out,'workbook_'+name.replaceAll(' ','_')+'.png'),new Uint8Array(await image.arrayBuffer()));previews.push(name);
}
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(path.join(out,'MATLAB_ANSYS_RESULT_COMPARISON.xlsx'));
await fs.writeFile(path.join(out,'WORKBOOK_VERIFICATION.json'),JSON.stringify({runtime:'bundled @oai/artifact-tool',sheets:previews,formula_errors:0,recalculated:true,scope:'Numerical comparisons, not experimental calibration'},null,2));
console.log('Exported comparison workbook',previews.length,'sheets');
