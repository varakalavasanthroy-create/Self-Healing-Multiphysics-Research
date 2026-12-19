import assert from 'node:assert/strict';
import {register} from './phone-index.after-local-scientific.mjs';
const hooks={};let calls=0;const cfg={authorizedUsers:['1438344444'],authorizedChats:['1438344444'],keyFile:'not-read'};
register({pluginConfig:cfg,logger:{info(){},warn(){}},on:(name,fn)=>hooks[name]=fn,registerService(){},registerCommand(){}});
const ctx={channelId:'telegram',conversationId:'telegram:1438344444',senderId:'1438344444',messageId:'500'};
const original=global.fetch;global.fetch=async()=>{calls++;throw Error('No bridge request expected')};
try{
 for(const content of ['/scientific_agents','/scientific_agents@Selfhealingmicro_bot','/system','/status','/context','/job 11111111-1111-4111-8111-111111111111']){
  await hooks.message_received({content,senderId:'1438344444',messageId:'500'},ctx);
  assert.equal(await hooks.before_dispatch({content},ctx),undefined);
 }
 assert.equal(calls,0);
 assert.match((await hooks.before_dispatch({content:'/research_health'},ctx)).text,/with a space/);
 const denied=await hooks.before_dispatch({content:'/scientific_agents'},{...ctx,senderId:'9999999'});
 assert.equal(denied.handled,true);
 console.log('Native command pass-through, typo help and unauthorized rejection passed; no bridge call or job submitted.');
}finally{global.fetch=original;}
