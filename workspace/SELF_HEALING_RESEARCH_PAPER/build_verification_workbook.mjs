import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const root=new URL('./',import.meta.url);
const data=JSON.parse(await fs.readFile(new URL('source_data/final_data.json',root),'utf8'));
const wb=Workbook.create();
function sheet(name,headers,rows){const s=wb.worksheets.add(name);const values=[headers,...rows];s.getRange('A1').write(values);const last=String.fromCharCode(64+headers.length);s.getRange(`A1:${last}${values.length}`).format.font={name:'Arial',size:10};s.getRange(`A1:${last}1`).format={fill:'#173C50',font:{name:'Arial',bold:true,color:'#FFFFFF'}};s.getRange(`A1:${last}${values.length}`).format.columnWidth=150;s.getRange(`A1:${last}${values.length}`).format.rowHeight=32;return s;}
sheet('Verification',['Quantity','Value','Units','Evidence','Limitation'],[
['Analytical peak',16.8008718218197,'MPa','Historical MATLAB CSV','Fresh symbolic solve unavailable'],['PDE peak',16.7209115345097,'MPa','Historical PDE CSV','No fresh PDE solve'],['Relative difference',data.matlab_relative_error,'fraction','Recalculated historical values','Same idealized spherical problem'],['Candidate cases',240,'cases','Stage 1 registry','Zero new production solver completions'],['New / capillary / regression tests','8 / 5 / 86','tests','Stage 1 records','Not experimental validation'],['Volume-equivalent length',1.755427,'μm','CFD01_L0_A07 at 30 μs','Fails original 4 μm screen']]);
sheet('Structural',['Case','Mode','Elements','Nodes','SIF error %','J error %','Native RST exists','Case record matches','Warnings'],data.structural.map(r=>[r.case,r.mode,r.elements,r.nodes,r.SIF_error_percent,r.J_error_percent,r.native_rst_exists,r.comparison_matches,r.warnings]));
sheet('Fluent matched',['Case','Time s','Fixed ROI liquid m³','Global integrated m³','Recomputed relative drift','Source'],data.matched.map(r=>[r.case,Number(r.time_s),Number(r.liquid_in_fixed_ROI_m3),r.independent_total_m3,r.independent_relative_drift,r.source]));
sheet('Materials',['Parameter','MATLAB','CFD','Quality'],data.materials.map(r=>[r.parameter,r.MATLAB,r.CFD,r.quality]));
wb.recalculate();
const inspection=await wb.inspect({kind:'region',sheetId:'Verification',range:'A1:E7',maxChars:2500,tableMaxRows:7});
await fs.writeFile(new URL('qa/workbook-inspection.json',root),JSON.stringify(inspection));
const preview=await wb.render({sheetName:'Verification',range:'A1:E7',scale:1.4,format:'png'});await fs.writeFile(new URL('qa/workbook-preview.png',root),new Uint8Array(await preview.arrayBuffer()));
await (await SpreadsheetFile.exportXlsx(wb)).save(new URL('RESULTS_VERIFICATION_TABLE.xlsx',root).pathname.replace(/^\/([A-Z]:)/,'$1'));
console.log('Workbook exported with four populated sheets.');
