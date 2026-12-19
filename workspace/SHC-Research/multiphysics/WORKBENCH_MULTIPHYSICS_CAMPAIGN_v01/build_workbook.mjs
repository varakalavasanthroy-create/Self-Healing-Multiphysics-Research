import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const folder = process.argv[2];
const data = JSON.parse(await fs.readFile(path.join(folder,"WORKBOOK_INPUT.json"),"utf8"));
if (data.registry.length !== 241 || data.stages.length !== 15) throw new Error("Evidence rows missing");
const book = Workbook.create();
const configs = [
  ["Stage status",data.stages,[9,29,29,65,48]],
  ["Verified quantities",data.metrics,[49,31,19,14,14,27]],
  ["Candidate registry",data.registry,[24,16,12,30,19,19,17,28,31,32,55,57,29,33,32,32,28,24,28,25,23,25,40,35,36]],
];
const col = n => "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[n-1];
for (const [name, rows, widths] of configs) {
  const s = book.worksheets.add(name);
  const w = rows[0].length;
  s.showGridLines = false;
  s.getRange(`A1:${col(w)}${rows.length}`).values = rows;
  s.getRange(`A1:${col(w)}1`).format.fill = "#163449";
  s.getRange(`A1:${col(w)}1`).format.font.color = "#FFFFFF";
  s.getRange(`A1:${col(w)}1`).format.font.bold = true;
  s.getRange(`A1:${col(w)}1`).format.rowHeight=30;
  s.getRange(`A1:${col(w)}1`).format.wrapText = true;
  for (let n=1;n<=w;n++) s.getRange(`${col(n)}:${col(n)}`).format.columnWidth=widths[n-1] ?? 32;
  if (name==="Stage status") {
    s.getRange("C2:E15").format.wrapText=true;
    s.getRange("A2:E15").format.rowHeight=51;
  }
  if (name==="Verified quantities") {
    s.getRange("C2:C10").setNumberFormat("0.000000E+00");
    s.getRange("E2:E10").setNumberFormat("0.000000E+00");
  }
  s.freezePanes.freezeRows(1);
}
book.recalculate();
const summary=await book.inspect({kind:"region",sheetId:"Stage status",range:"A1:C15",maxChars:2800});
console.log(summary.ndjson);
const file=await SpreadsheetFile.exportXlsx(book);
await file.save(path.join(folder,"COMPLETE_14_STAGE_STATUS.xlsx"));
