const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const { diffFacts } = require(path.join(root, 'tool_review', 'Aboudjem', 'cli', 'lib', 'facts.js'));
const readJson = file => JSON.parse(fs.readFileSync(file, 'utf8'));
const before = new Map(readJson(path.join(__dirname, 'editorial_inputs.json')).map(row => [row.id, row.before]));
const edits = readJson(path.join(root, 'Approved_Editorial_Changes.json'));
const results = edits.map(row => ({
  id: row.id,
  ...diffFacts(before.get(row.id), row.after)
}));
fs.writeFileSync(path.join(root, 'editorial_runs', 'aboudjem_fact_check.json'),
  JSON.stringify(results, null, 2) + '\n');
if (results.some(result => !result.ok)) {
  console.error('Review extracted facts flagged by Aboudjem Humanizer.');
  process.exitCode = 1;
}
console.log('Checked ' + results.length + ' approved edits with Aboudjem’s fact comparison.');
