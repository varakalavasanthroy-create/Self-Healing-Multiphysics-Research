import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [dataFile, workbookFile, previewFolder] = process.argv.slice(2);
if (!dataFile || !workbookFile || !previewFolder) {
  throw new Error("Usage: node build_validation_workbook_v11.mjs data.json output.xlsx previews");
}
try {
  await fs.access(workbookFile);
  throw new Error(`Workbook already exists: ${workbookFile}`);
} catch (error) {
  if (error.code !== "ENOENT") throw error;
}

const data = JSON.parse(await fs.readFile(dataFile, "utf8"));
const book = Workbook.create();
const palette = {
  text: "#182F37", header: "#344C56", accent: "#0C6155", stripe: "#F2F6F6",
  white: "#FFFFFF", amber: "#825408", amberFill: "#FFF6DF", red: "#9B2939", redFill: "#FCF0F1",
};
const sheets = [
  { name: "V11 validation", rows: data.metrics, start: 4, title: "G01 validation · Workbench V11",
    context: "Original epoxy–PMMA model, conditional cohesive law and independent Fluent fixture",
    width: [184, 324, 113, 133, 83, 275, 372], preview: "A1:G13", stateCol: 5, valueColumns: [2, 3] },
  { name: "Stage status", rows: data.stages, start: 4, title: "Research stage status",
    context: "Scientific decisions for the original project and archived 240-case registry",
    width: [62, 190, 225, 381, 350], preview: "A1:E18", stateCol: 2, valueColumns: [] },
  { name: "Material evidence", rows: data.materials, start: 1,
    width: [70, 102, 263, 111, 95, 185, 240, 240, 360, 312], preview: "A1:H9", stateCol: 6, valueColumns: [3] },
  { name: "Candidate registry", rows: data.registry, start: 1,
    width: [110, 111, 65, 195, 146, 153, 103, 237, 186, 210, 250, 297, 212, 198, 248,
      177, 178, 170, 154, 132, 133, 127, 159, 151, 184], preview: "A1:I7", stateCol: 9, valueColumns: [] },
];

function paragraphHeight(value, pixels) {
  if (typeof value !== "string") return 1;
  const length = Math.max(4, Math.floor((pixels - 15) / 6.1));
  return value.split("\n").reduce((sum, line) => sum + Math.max(1, Math.ceil(line.length / length)), 0);
}

function highlight(cell, text) {
  if (/rejected|failed/i.test(text)) {
    cell.format.fill = palette.redFill;
    cell.format.font.color = palette.red;
  } else if (/blocked|conditional|unavailable|awaiting|pending|unconfirmed/i.test(text)) {
    cell.format.fill = palette.amberFill;
    cell.format.font.color = palette.amber;
  }
}

for (const spec of sheets) {
  const { name, rows, start, title, context, width, stateCol, valueColumns } = spec;
  if (!rows.length || rows.some(row => row.length !== width.length)) throw new Error(`Malformed rows for ${name}`);
  const sheet = book.worksheets.add(name);
  sheet.showGridLines = false;
  const dataRange = sheet.getRangeByIndexes(start - 1, 0, rows.length, width.length);
  dataRange.values = rows;
  dataRange.format.font.name = "Arial";
  dataRange.format.font.size = 10;
  dataRange.format.font.color = palette.text;
  dataRange.format.wrapText = true;
  dataRange.format.verticalAlignment = "center";
  width.forEach((pixels, col) => {
    sheet.getCell(start - 1, col).format.columnWidthPx = pixels;
  });
  if (title) {
    const titleCell = sheet.getRange("A2");
    titleCell.values = [[title]];
    titleCell.format.font.name = "Arial";
    titleCell.format.font.size = 15;
    titleCell.format.font.bold = true;
    titleCell.format.font.color = palette.text;
    titleCell.format.rowHeightPx = 27;
    const contextCell = sheet.getRange("A3");
    contextCell.values = [[context]];
    contextCell.format.font.name = "Arial";
    contextCell.format.font.size = 10;
    contextCell.format.font.italic = true;
    contextCell.format.rowHeightPx = 24;
  }
  if (name === "V11 validation") sheet.tabColor = palette.accent;
  const header = sheet.getRangeByIndexes(start - 1, 0, 1, width.length);
  header.format.fill = palette.header;
  header.format.font.color = palette.white;
  header.format.font.bold = true;
  header.format.horizontalAlignment = "center";
  header.format.rowHeightPx = start === 1 ? 40 : 34;
  header.format.borders = { insideVertical: { style: "thin", color: palette.white } };
  for (let i = 1; i < rows.length; i += 1) {
    const index = start - 1 + i;
    const row = sheet.getRangeByIndexes(index, 0, 1, width.length);
    const lines = Math.max(...rows[i].map((value, col) => paragraphHeight(value, width[col])));
    row.format.rowHeightPx = Math.max(25, 14 + 16 * lines);
    if (i % 2 === 0) row.format.fill = palette.stripe;
    highlight(sheet.getCell(index, stateCol), String(rows[i][stateCol] || ""));
  }
  sheet.freezePanes.freezeRows(start);
  for (const col of valueColumns) {
    sheet.getRangeByIndexes(start, col, rows.length - 1, 1).setNumberFormat("0.00000E+00");
  }
}

const comparison = data.comparison_formula;
const results = book.worksheets.getItem("V11 validation");
const calcCell = results.getRange(comparison.cell);
calcCell.formulas = [[comparison.formula]];
calcCell.setNumberFormat("0.0000%");

// Test the simple ratio against a temporary input change, then restore the archived value.
const numeratorAddress = /^=(D\d+)\/C\d+$/.exec(comparison.formula)?.[1];
if (!numeratorAddress) throw new Error("Malformed validation formula");
const numerator = results.getRange(numeratorAddress);
const observedValue = numerator.values[0][0];
if (typeof observedValue !== "number") throw new Error("Missing observed energy input");
numerator.values = [[observedValue * 2]];
book.recalculate();
if (Math.abs(calcCell.values[0][0] - 2 * comparison.expected) > 1e-13) {
  throw new Error("The formula did not respond to an independent input change");
}
numerator.values = [[observedValue]];
book.recalculate();
const actual = calcCell.values[0][0];
if (typeof actual !== "number" || Math.abs(actual - comparison.expected) > 1e-13) {
  throw new Error(`Unexpected energy ratio: ${actual}, expected ${comparison.expected}`);
}
const errors = await book.inspect({
  kind: "match", searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options: { useRegex: true, maxResults: 15 },
});
console.log(errors.ndjson);
if (/"kind":"match"/.test(errors.ndjson)) throw new Error("Workbook contains formula errors");
await fs.mkdir(previewFolder, { recursive: true });
for (const { name, preview } of sheets) {
  const previewImage = await book.render({ sheetName: name, range: preview, scale: 1 });
  await fs.writeFile(path.join(previewFolder, name + ".png"), new Uint8Array(await previewImage.arrayBuffer()));
}
await fs.mkdir(path.dirname(workbookFile), { recursive: true });
const xlsx = await SpreadsheetFile.exportXlsx(book);
await xlsx.save(workbookFile);
console.log(JSON.stringify({ workbook: workbookFile, ratio: actual, sheets: sheets.length, cases: data.registry.length - 1 }));
