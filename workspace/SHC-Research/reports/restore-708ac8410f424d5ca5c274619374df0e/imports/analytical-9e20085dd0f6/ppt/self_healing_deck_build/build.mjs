import fs from 'node:fs/promises';
import {Presentation, PresentationFile} from 'file:///C:/Users/vasan/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import {build} from './deck.mjs';
import {applyPresentationChartFont} from 'file:///C:/Users/vasan/.codex/plugins/cache/openai-primary-runtime/presentations/26.1030.10813/skills/presentations/container_tools/artifact_tool_utils.mjs';
const dir='C:/Users/vasan/OneDrive/Desktop/self healinh/claude_code project/ppt/self_healing_deck_build';
const p=Presentation.create({slideSize:{width:1280,height:720}});
build(p);
for (const sl of p.slides.items) for (const ch of sl.charts.items) applyPresentationChartFont(ch,{fontFamily:'Arial'});
await fs.writeFile(dir+'/deck.json',JSON.stringify(p.toProto()));
console.log('Built',p.slides.items.length,'slides');
await (await PresentationFile.exportPptx(p)).save(dir+'/candidate.pptx');
console.log('PPTX exported');
for(let i=0;i<p.slides.items.length;i++){
 const sl=p.slides.items[i];
 await fs.writeFile(dir+'/slide-'+String(i+1).padStart(2,'0')+'.png',new Uint8Array(await (await p.export({slide:sl,format:'png',scale:1.5})).arrayBuffer()));
 await fs.writeFile(dir+'/slide-'+String(i+1).padStart(2,'0')+'.layout.json',await (await sl.export({format:'layout'})).text());
 console.log('Rendered',i+1);
}
