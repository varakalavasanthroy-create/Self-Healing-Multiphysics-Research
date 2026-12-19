import fs from 'node:fs/promises';
import {mathjax} from 'mathjax-full/js/mathjax.js';
import {TeX} from 'mathjax-full/js/input/tex.js';
import {SVG} from 'mathjax-full/js/output/svg.js';
import {liteAdaptor} from 'mathjax-full/js/adaptors/liteAdaptor.js';
import {RegisterHTMLHandler} from 'mathjax-full/js/handlers/html.js';
import sharp from 'sharp';
const ad=liteAdaptor();RegisterHTMLHandler(ad);
const doc=mathjax.document('',{InputJax:new TeX(),OutputJax:new SVG({fontCache:'none'})});
let i=0;const pages=JSON.parse(await fs.readFile('MANUSCRIPT_CONTENT.json','utf8'));
for(const b of pages.flat())if(b[0]==='eq'){
 const node=doc.convert(b[2],{display:true});let svg=ad.outerHTML(ad.firstChild(node));
 await fs.writeFile(`RESEARCH_FIGURES/equation_${++i}.svg`,svg);
 await sharp(Buffer.from(svg),{density:350}).png().toFile(`RESEARCH_FIGURES/equation_${i}.png`);
}
console.log(i,'equations rendered from manuscript TeX');
