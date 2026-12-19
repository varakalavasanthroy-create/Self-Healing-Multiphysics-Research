const fs=require('fs');
const path=require('path');
const {pathToFileURL}=require('url');
const {chromium}=require('C:/Users/vasan/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const page=await browser.newPage({viewport:{width:1440,height:1100}});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.join(__dirname,'dashboard.html')).href);
 await page.waitForFunction(()=>typeof Chart==='function'&&document.querySelector('#volume').textContent.length>0);
 const scenarios=[];
 for(let i=0;i<4;i++){
  await page.selectOption('#scenario',String(i));
  const state=await page.evaluate(()=>({cards:[...document.querySelectorAll('.number')].map(e=>e.textContent),rows:document.querySelectorAll('#stages tr').length,charts:Object.keys(Chart.instances).length,overflow:document.documentElement.scrollWidth>innerWidth}));
  if(state.rows!==5||state.charts!==2||state.overflow)throw Error(JSON.stringify(state));
  if((i===0||i===2)&&!state.cards[1].startsWith('0.00'))throw Error('Negative control must show zero flow');
  scenarios.push(state);
 }
 await page.selectOption('#scenario','1');
 await page.screenshot({path:path.join(__dirname,'dashboard_preview.png'),fullPage:true});
 await page.setViewportSize({width:390,height:844});
 await page.waitForTimeout(500);
 if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Mobile overflow');
 if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync(path.join(__dirname,'results','dashboard_checks.json'),JSON.stringify({passed:true,scenarioChecks:scenarios,mobileWidth:390,pageErrors:errors},null,2));
 console.log('Dashboard: four scenarios, two live charts, five stage rows, desktop/mobile layout passed.');
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
