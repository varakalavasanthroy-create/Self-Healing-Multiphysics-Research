const {chromium}=require('../vendor/omniroute-main/node_modules/playwright');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 const page=await browser.newPage({viewport:{width:1440,height:1200}});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:20130/',{waitUntil:'domcontentloaded'});
 await page.waitForSelector('#cards article',{timeout:30000});
 const labels=await page.locator('#cards h2').allTextContents();
 for(const wanted of ['Primary AI','Fallback AI','Last Failure','Prefect State','ANSYS State','MATLAB State','Last Notification']){
   if(!labels.includes(wanted))throw Error('Missing card '+wanted);
 }
 if(errors.length)throw Error(errors.join('\n'));
 await page.screenshot({path:path.resolve(__dirname,'../reports/status-dashboard.png'),fullPage:true});
 require('node:fs').writeFileSync(path.resolve(__dirname,'../reports/dashboard-test.json'),JSON.stringify({passed:true,cards:labels,browser_errors:errors},null,2));
 await browser.close();console.log('Live local dashboard rendered; required status cards verified.');
})().catch(e=>{console.error(e.message);process.exit(1)});
