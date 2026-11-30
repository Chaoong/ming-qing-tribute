// Serialize the audited row matrices through an artifact-tool workbook.
// The library currently exports XLSX but has no documented CSV writer; CSV
// escaping below operates on the workbook's authored cell values.
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const artifactModule = process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES
  ? pathToFileURL(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs')).href
  : '@oai/artifact-tool';
const { Workbook } = await import(artifactModule);

const [payloadPath, outputDir] = process.argv.slice(2);
if (!payloadPath || !outputDir) throw new Error('usage: build_csv.mjs payload.json output-dir');
const payload=JSON.parse(await fs.readFile(payloadPath,'utf8'));
await fs.mkdir(outputDir,{recursive:true});
function csvField(x) {
  const t=String(x??'');
  return /[",\r\n]/.test(t) ? '"'+t.replaceAll('"','""')+'"' : t;
}
for (const [filename,{headers,rows}] of Object.entries(payload)) {
  const workbook=Workbook.create();
  const sheet=workbook.worksheets.add('Data');
  const matrix=[headers,...rows.map(row=>headers.map(h=>row[h]??''))];
  sheet.getRangeByIndexes(0,0,matrix.length,headers.length).values=matrix;
  const authored=sheet.getRangeByIndexes(0,0,matrix.length,headers.length).values;
  if (authored.length!==matrix.length || authored[0].length!==headers.length) throw new Error(`range size ${filename}`);
  const csv='\uFEFF'+authored.map(r=>r.map(csvField).join(',')).join('\r\n')+'\r\n';
  await fs.writeFile(path.join(outputDir,filename),csv,'utf8');
  console.log(`${filename}\t${rows.length} rows`);
}
