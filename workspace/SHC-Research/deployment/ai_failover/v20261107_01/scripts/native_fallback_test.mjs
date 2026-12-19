// CONTROLLED SIMULATION: primary responses are fixtures, never a real provider.
import fs from 'node:fs';
import path from 'node:path';
import {handleComboChat} from '../vendor/omniroute-main/open-sse/services/combo.ts';
const base=path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/,'$1')),'..');
let mode='quota'; const attempts=[]; const logs=[];
const log=Object.fromEntries(['info','warn','error','debug'].map(k=>[k,(...args)=>logs.push({level:k,args})]));
const combo={name:'SHC_CONTROLLED_SIMULATION',strategy:'priority',models:['openai/shc-fixture','ollama/gemma4:e4b'],config:{maxRetries:0,healthCheckEnabled:false,trackMetrics:false}};
const fixture=(content,model='SHC_SIMULATED_PRIMARY')=>new Response(JSON.stringify({model,choices:[{index:0,message:{role:'assistant',content},finish_reason:'stop'}]}),{status:200,headers:{'Content-Type':'application/json'}});
const run=()=>handleComboChat({body:{model:combo.name,messages:[{role:'user',content:'Reply LOCAL_FALLBACK_OK only.'}],stream:false},combo,log,
 handleSingleModel:async(body,model)=>{
   attempts.push({mode,model});
   if(model.startsWith('openai/')) {
     if(mode==='quota')return new Response(JSON.stringify({error:{code:'insufficient_quota',message:'CONTROLLED SIMULATION: quota exhausted'}}),{status:429,headers:{'Content-Type':'application/json'}});
     if(mode==='auth')return new Response(JSON.stringify({error:{code:'invalid_api_key',message:'CONTROLLED SIMULATION: invalid credential'}}),{status:401,headers:{'Content-Type':'application/json'}});
     return fixture('SHC_SIMULATED_PRIMARY_RECOVERED');
   }
   // Real local inference, no cloud and no tools/engineering side effects.
   const r=await fetch('http://127.0.0.1:11434/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({model:'gemma4:e4b',messages:body.messages,stream:false,think:false,keep_alive:0,options:{num_ctx:8192,num_predict:40,temperature:0}})});
   const d=await r.json(); if(!r.ok)return new Response(JSON.stringify(d),{status:r.status});
   return fixture(d.message.content,d.model);
 }});
const first=await run(); const fallback=await first.json();
if(!first.ok || !attempts.some(x=>x.model.startsWith('ollama/')))throw Error('Native fallback did not execute');
mode='recovered'; const second=await run(); const recovery=await second.json();
if(recovery.model!=='SHC_SIMULATED_PRIMARY')throw Error('Primary retry did not run');
fs.writeFileSync(path.join(base,'reports/native-fallback-test.json'),JSON.stringify({test_class:'CONTROLLED PRIMARY QUOTA SIMULATION + REAL OLLAMA FALLBACK',primary_is_real:false,fallback_is_real:true,attempts,fallback,recovery,logs},null,2));
console.log('PASS: native OmniRoute fallback ran real Ollama, then retried the simulated primary successfully.');
