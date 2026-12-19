import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const [folder, previews] = process.argv.slice(2);
const { stages, metrics, registry } = JSON.parse(await fs.readFile(path.join(folder, "WORKBOOK_INPUT.json"), "utf8"));
const book = Workbook.create();
if (stages.length !== 15 || registry.length !== 241) throw new Error("Research coverage is incomplete");

const sheets = [
  { name: "Stage status", rows: stages, widths: [9, 28, 38, 66, 62], preview: "A1:E15" },
  { name: "Validation", rows: metrics, widths: [49, 53, 18, 13, 21, 35], preview: "A1:F" + metrics.length },
  { name: "Candidate registry", rows: registry, widths: [21, 15, 10, 43, 18, 17, 14, 30, 24, 50, 55, 59, 70, 34, 32, 32, 28, 24, 28, 25, 23, 25, 40, 35, 36], preview: "A1:G9" },
];
for (const { name, rows, widths } of sheets) {
  const sheet = book.worksheets.add(name);
  const column = index => String.fromCharCode(65 + index);
  const last = column(rows[0].length - 1);
  const header = sheet.getRange(`A1:${last}1`);
  sheet.showGridLines = false;
  sheet.getRange(`A1:${last}${rows.length}`).values = rows;
  header.format.fill = "#163449";
  header.format.font.color = "#FFFFFF";
  header.format.font.bold = true;
  header.format.wrapText = true;
  header.format.rowHeight = 31;
  widths.forEach((width, index) => {
    sheet.getRange(`${column(index)}:${column(index)}`).format.columnWidth = width;
  });
  if (name === "Stage status") {
    sheet.getRange("B2:E15").format.wrapText = true;
    sheet.getRange("A2:E15").format.rowHeight = 55;
  } else if (name === "Validation") {
    sheet.getRange(`A2:F${rows.length}`).format.rowHeight = 31;
    sheet.getRange(`A2:B${rows.length}`).format.wrapText = true;
    sheet.getRange(`C2:C${rows.length}`).setNumberFormat("0.000000E+00");
    sheet.getRange(`E2:E${rows.length}`).setNumberFormat("0.000000E+00");
    rows.slice(1).forEach((row, index) => {
      if (row[5] === "Fail") sheet.getRange(`F${index + 2}`).format.font.color = "#92232F";
    });
  }
  sheet.freezePanes.freezeRows(1);
}
book.recalculate();
const check = await book.inspect({ kind: "region", sheetId: "Validation", range: `C2:F${metrics.length}`, maxChars: 2200 });
console.log(check.ndjson);
const errors = await book.inspect({ kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options: { useRegex: true, maxResults: 20 } });
console.log(errors.ndjson);
await fs.mkdir(previews, { recursive: true });
for (const { name, preview } of sheets) {
  const image = await book.render({ sheetName: name, range: preview, scale: 1 });
  await fs.writeFile(path.join(previews, name + ".png"), new Uint8Array(await image.arrayBuffer()));
}
const output = await SpreadsheetFile.exportXlsx(book);
await output.save(path.join(folder, "MATLAB_MECHANICAL_FLUENT_COMPARISON.xlsx"));
