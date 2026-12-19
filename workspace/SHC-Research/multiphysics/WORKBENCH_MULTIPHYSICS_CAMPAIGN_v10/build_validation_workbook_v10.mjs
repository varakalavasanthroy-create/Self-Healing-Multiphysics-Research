import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [dataFile, workbookFile, previewFolder] = process.argv.slice(2);
if (!dataFile || !workbookFile || !previewFolder) {
  throw new Error("Usage: node build_validation_workbook_v10.mjs data.json output.xlsx previews");
}
try {
  await fs.access(workbookFile);
  throw new Error(`Workbook already exists: ${workbookFile}`);
} catch (error) {
  if (error.code !== "ENOENT") throw error;
}
const data = JSON.parse(await fs.readFile(dataFile, "utf8"));
const book = Workbook.create();
const C = { ink: "#192E39", slate: "#344E5A", teal: "#0B6259", faint: "#F2F6F6", line: "#BCCCD2",
  white: "#FFFFFF", fail: "#992D37", failFill: "#FCF0F1", amber: "#8D6010", amberFill: "#FFF6DF" };

const sheets = [
  { name: "V10 validation", rows: data.metrics, start: 4, title: "G01 validation · Workbench V10",
    note: "Original epoxy matrix and PMMA shell · Stationary Mode I and Fluent evidence",
    width: [200, 279, 110, 68, 110, 198, 390], preview: "A1:G13", highlighted: 5 },
  { name: "Stage status", rows: data.stages, start: 4, title: "Stage 1–14 decisions",
    note: "Numerical results and physical admission are tracked by stage.",
    width: [63, 176, 233, 405, 285], preview: "A1:E19", highlighted: 2 },
  { name: "Material evidence", rows: data.materials, start: 1,
    width: [58, 93, 248, 115, 83, 170, 195, 221, 245, 278], preview: "A1:J10", highlighted: 6 },
  { name: "PMMA assignments", rows: data.assignments, start: 1,
    width: [325, 105, 138, 219, 90, 117, 90, 99, 90, 170, 118, 90, 97, 158, 141, 135, 236, 112, 195, 118],
    preview: "A1:J9", highlighted: 3 },
  { name: "Candidate registry", rows: data.registry, start: 1,
    width: [102, 107, 58, 175, 128, 112, 103, 188, 184, 220, 240, 278, 195, 185, 247,
      163, 176, 165, 152, 134, 124, 120, 152, 145, 188], preview: "A1:H9", highlighted: 9 },
];

function lineCount(value, width) {
  if (typeof value !== "string") return 1;
  const usable = Math.max(5, Math.floor((width - 13) / 6.4));
  return value.split("\n").reduce((sum, line) => sum + Math.max(1, Math.ceil(line.length / usable)), 0);
}

function markStatus(cell, value) {
  if (/\b(?:rejected|failed)\b/i.test(value)) {
    cell.format.fill = C.failFill;
    cell.format.font.color = C.fail;
  } else if (/\b(?:blocked|awaiting|pending|conditional|running)\b|TARGET_UNKNOWN|UNASSIGNED/i.test(value)) {
    cell.format.fill = C.amberFill;
    cell.format.font.color = C.amber;
  }
}

for (const config of sheets) {
  const { name, rows, start, title, note, width, highlighted } = config;
  if (!rows.length || rows[0].length !== width.length || rows.some(row => row.length !== width.length)) {
    throw new Error(`Malformed rows for ${name}`);
  }
  const sheet = book.worksheets.add(name);
  sheet.showGridLines = false;
  if (name === "V10 validation") sheet.tabColor = C.teal;
  const block = sheet.getRangeByIndexes(start - 1, 0, rows.length, width.length);
  block.values = rows;
  block.format.font.name = "Arial";
  block.format.font.size = 10;
  block.format.font.color = C.ink;
  block.format.wrapText = true;
  block.format.verticalAlignment = "center";
  width.forEach((pixels, col) => {
    sheet.getRangeByIndexes(start - 1, col, 1, 1).format.columnWidthPx = pixels;
  });

  if (title) {
    const headerTitle = sheet.getRange("A2");
    headerTitle.values = [[title]];
    headerTitle.format.font.name = "Arial";
    headerTitle.format.font.size = 16;
    headerTitle.format.font.bold = true;
    headerTitle.format.font.color = C.ink;
    headerTitle.format.rowHeightPx = 26;
    const noteCell = sheet.getRange("A3");
    noteCell.values = [[note]];
    noteCell.format.font.name = "Arial";
    noteCell.format.font.size = 10;
    noteCell.format.font.color = C.slate;
    noteCell.format.rowHeightPx = 24;
    sheet.getRangeByIndexes(2, 0, 1, width.length).format.borders = {
      bottom: { style: "thin", color: C.line },
    };
  }

  const headings = sheet.getRangeByIndexes(start - 1, 0, 1, width.length);
  headings.format.fill = C.slate;
  headings.format.font.color = C.white;
  headings.format.font.bold = true;
  headings.format.horizontalAlignment = "center";
  headings.format.rowHeightPx = name === "Candidate registry" || name === "PMMA assignments" ? 42 : 34;
  headings.format.borders = { insideVertical: { style: "thin", color: C.white } };
  for (let i = 1; i < rows.length; i++) {
    const current = rows[i];
    const line = sheet.getRangeByIndexes(start + i - 1, 0, 1, width.length);
    const wrappedLines = Math.max(...current.map((value, col) => lineCount(value, width[col])));
    const minimumHeight = (name === "V10 validation" && current[6]) ? 58 : 24;
    line.format.rowHeightPx = Math.max(minimumHeight, 9 + 15 * wrappedLines);
    if (i % 2 === 0) line.format.fill = C.faint;
    markStatus(sheet.getCell(start + i - 1, highlighted), String(current[highlighted] || ""));
  }
  sheet.freezePanes.freezeRows(start);
  const bodyCol = col => sheet.getRangeByIndexes(start, col, rows.length - 1, 1);
  if (name === "V10 validation") {
    const fmt = "0.00000E+00";
    for (const col of [2, 4]) bodyCol(col).setNumberFormat(fmt);
    sheet.getRange(`C${data.ratio_row}`).formulas = [[`=C${data.ratio_row - 1}/E${data.ratio_row - 1}`]];
    sheet.getRange(`C${data.ratio_row}`).setNumberFormat("0.00");
  }
  if (name === "Material evidence") bodyCol(3).setNumberFormat("0.00000E+00");
  if (name === "PMMA assignments") {
    for (const col of [5, 10, 14]) bodyCol(col).setNumberFormat("0.000E+00");
    for (const col of [7, 12, 17]) bodyCol(col).setNumberFormat("#,##0");
  }
}

book.recalculate();
const validation = book.worksheets.getItem("V10 validation");
const ratio = validation.getRange(`C${data.ratio_row}`).values[0][0];
if (typeof ratio !== "number" || Math.abs(ratio - data.failure_ratio) > 1e-10) {
  throw new Error(`The formula returned ${ratio}; expected ${data.failure_ratio}`);
}
const check = await book.inspect({ kind: "region", sheetId: "V10 validation", range: "A4:F8", maxChars: 1900 });
console.log(check.ndjson);
const errors = await book.inspect({ kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",
  options: { useRegex: true, maxResults: 15 } });
console.log(errors.ndjson);
if (/"kind":"match"/.test(errors.ndjson)) throw new Error("Workbook contains an Excel error");
await fs.mkdir(previewFolder, { recursive: true });
for (const { name, preview } of sheets) {
  const image = await book.render({ sheetName: name, range: preview, scale: 1 });
  await fs.writeFile(path.join(previewFolder, name + ".png"), new Uint8Array(await image.arrayBuffer()));
}
await fs.mkdir(path.dirname(workbookFile), { recursive: true });
const xlsx = await SpreadsheetFile.exportXlsx(book);
await xlsx.save(workbookFile);
console.log(JSON.stringify({ workbook: workbookFile, sheets: sheets.length, ratio, retryStatus: data.retry_status }));
