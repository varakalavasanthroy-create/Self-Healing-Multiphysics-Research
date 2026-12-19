// Headless QA of the versioned existing dashboard; no existing browser profile.
const fs=require('fs');
const path=require('path');
const {pathToFileURL}=require('url');
const {chromium}=require('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
 const errors=[];let report;
 try {
  const page=await browser.newPage({viewport:{width:1440,height:1050},deviceScaleFactor:1});
  page.on('pageerror',e=>errors.push(e.message));
  await page.route(/^https?:/,r=>r.abort());
  await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href,{waitUntil:'load'});
  await page.waitForFunction(()=>document.querySelector('#volume')?.textContent.length>0);
  const options=await page.locator('#scenario option').count();
  if(options!==4)throw Error('Expected four archival scenario controls');
  await page.selectOption('#scenario','0');const zero=await page.locator('#volume').innerText();
  await page.selectOption('#scenario','1');const connected=await page.locator('#volume').innerText();
  if(zero===connected)throw Error('Scenario switch did not update volume');
  const status=await page.locator('#engineering-evidence').innerText();
  if(!status.includes('REQUIRES EXPERIMENT')||!status.includes('BLOCKED'))throw Error('Critical evidence gates hidden');
  const desktopOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
  await page.screenshot({path:path.join(__dirname,'desktop_top.png')});
  await page.setViewportSize({width:390,height:844});
  const mobileOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
  await page.screenshot({path:path.join(__dirname,'mobile_top.png')});
  const charts=await page.locator('canvas').count();
  if(charts!==2||desktopOverflow||mobileOverflow||errors.length)throw Error('Dashboard QA failed: '+JSON.stringify({charts,desktopOverflow,mobileOverflow,errors}));
  report={status:'PASSED',browser:browser.version(),scenario_options:options,scenario0_volume:zero,scenario1_volume:connected,
    charts,desktopOverflow,mobileOverflow,script_errors:errors,network:'All HTTP(S) requests blocked; embedded dashboard tested offline',
    scientific_validation:'NOT_INFERRED',executed_utc:new Date().toISOString()};
 } finally {await browser.close();}
 fs.writeFileSync(path.join(__dirname,'browser_verification.json'),JSON.stringify(report,null,2));
 console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exitCode=1;});
