import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {register} from './index.mjs';
test('Underscore command has precise help and native context is preserved',async()=>{
 const hooks={};register({pluginConfig:{authorizedUsers:['1234567'],authorizedChats:['1234567'],keyFile:'not-used'},
 logger:{info(){},warn(){}},on:(n,f)=>hooks[n]=f,registerService(){},registerCommand(){}});
 const ctx={channelId:'telegram',conversationId:'1234567',senderId:'1234567',messageId:'20'};
 assert.match((await hooks.before_dispatch({content:'/research_health'},ctx)).text,/with a space/);
 assert.equal(await hooks.before_dispatch({content:'/context'},ctx),undefined);
});
test('Controlled cache loss reconciles authorized command, never invents a job',async()=>{
 const key=new URL('./CONTROLLED_FAKE_KEY.txt',import.meta.url);await fs.writeFile(key,'Z'.repeat(40));
 const hooks={};let calls=0;
 register({pluginConfig:{authorizedUsers:['1234567'],authorizedChats:['1234567'],keyFile:key},
 logger:{info(){},warn(){}},on:(n,f)=>hooks[n]=f,registerService(){},registerCommand(){}});
 const original=global.fetch;
 global.fetch=async()=>{calls++;return {ok:true,json:async()=>({id:'CONTROLLED_RECEIPT',duplicate:true,acknowledgement:'CONTROLLED backend-confirmed receipt; no real solver'})}};
 try{
  const ctx={channelId:'telegram',conversationId:'1234567',senderId:'1234567',messageId:'10'};
  let result=await hooks.before_dispatch({content:'/research health'},ctx);
  assert.match(result.text,/CONTROLLED_RECEIPT/);assert.equal(calls,1);
  await hooks.before_dispatch({content:'/research health'},ctx);assert.equal(calls,1);
  await hooks.before_dispatch({content:'/research health'},{...ctx,senderId:'9999999'});assert.equal(calls,1);
  result=await hooks.before_dispatch({content:'arbitrary unapproved simulation'},{...ctx,messageId:'11'});
  assert.match(result.text,/No scientific job is confirmed/);assert.equal(calls,1);
 }finally{global.fetch=original;}
});
