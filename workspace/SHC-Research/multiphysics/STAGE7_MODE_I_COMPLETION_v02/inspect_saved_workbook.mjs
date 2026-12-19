import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const here=path.dirname(fileURLToPath(import.meta.url));
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(here,'G01_MATLAB_MECHANICAL_COMPARISON.xlsx')));
wb.recalculate();
const source=JSON.parse(await fs.readFile(path.join(here,'G01_COMPOSITE64_NATIVE_READBACK.json'),'utf8'));
const output=wb.worksheets.getItem('Comparison');
if(Math.abs(output.getRange('D9').values[0][0]-source.states[4].max_exact_parent_face_opening_m*1e12)>1e-9)
 throw Error('Saved whole-parent opening failed independent source check');
if(output.getRange('F10').values[0][0]!=='Over 5%')throw Error('Sampled-peak screen was lost');
if(output.getRange('C5').values[0][0]!=='Calibration required')throw Error('Physical admission changed');
console.log((await wb.inspect({kind:'table',range:'Comparison!B8:G13',include:'values,formulas',maxChars:4000})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},maxChars:1000})).ndjson);
await fs.mkdir(path.join(here,'workbook_saved_previews'),{recursive:true});
for(const [name,range] of [['Comparison','B2:G22'],['Native states','B2:K15'],['MATLAB Python','B2:G12'],['14 stages','B2:D19']]){
 const image=await wb.render({sheetName:name,range,scale:1,format:'png'});
 await fs.writeFile(path.join(here,'workbook_saved_previews',name.replaceAll(' ','_')+'.png'),new Uint8Array(await image.arrayBuffer()));
}
await fs.writeFile(path.join(here,'WORKBOOK_REIMPORT_CHECK.json'),JSON.stringify({status:'PASS_SAVED_ARTIFACT_IMPORT',
 whole_parent_source_matches:true,sampled_peak_over5pct_preserved:true,physical_admission_requires_calibration:true,
 native_Excel_application_used:false,saved_book_reexported:false},null,2));
console.log('PASS_SAVED_ARTIFACT_IMPORT');
