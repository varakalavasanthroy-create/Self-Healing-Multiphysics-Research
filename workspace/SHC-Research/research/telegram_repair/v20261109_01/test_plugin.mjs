import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {authorizedIdentity,numericIdentity,verifiedMedia,register} from './index.mjs';

const cfg={authorizedUsers:['1234567'],authorizedChats:['1234567'],keyFile:'not-read-by-registration'};
test('Native Telegram identity and private chat are both required',()=>{
  assert.equal(numericIdentity('telegram:1234567'),'1234567');
  assert.equal(numericIdentity('-1234567'),null);
  assert.equal(authorizedIdentity({senderId:'9999999'},{channelId:'telegram',conversationId:'1234567'},cfg),null);
  assert.equal(authorizedIdentity({senderId:'1234567',isGroup:true},{channelId:'telegram',conversationId:'1234567'},cfg),null);
  assert.equal(authorizedIdentity({senderId:'1234567'},{channelId:'telegram',conversationId:'1234567'},cfg).sender,'1234567');
});
test('Only already-staged contained regular files are readable',async()=>{
  const root=await fs.mkdtemp(path.join(os.tmpdir(),'shc-plugin-test-'));
  try{
    const inbound=path.join(root,'inbound');await fs.mkdir(inbound);
    const file=path.join(inbound,'image.png');await fs.writeFile(file,Buffer.from('controlled fixture'));
    assert.equal((await verifiedMedia(file,inbound)).length,18);
    const external=path.join(root,'private.txt');await fs.writeFile(external,'unapproved');
    await assert.rejects(verifiedMedia(external,inbound),/escapes/);
  }finally{
    assert.equal(path.dirname(path.resolve(root)),path.resolve(os.tmpdir()));
    assert.ok(path.basename(root).startsWith('shc-plugin-test-'));
    await fs.rm(root,{recursive:true,force:true});
  }
});
test('Native status is preserved; commands have authorization and no model/exec tools',()=>{
  const commands=[],hooks=[],services=[];
  register({pluginConfig:cfg,logger:{info(){},warn(){}},
    registerCommand:c=>commands.push(c),on:(name,fn)=>hooks.push(name),registerService:s=>services.push(s)});
  assert.deepEqual(commands.map(c=>c.name),['system','job']);
  assert.ok(commands.every(c=>c.requiresAuth===true));
  assert.deepEqual(hooks,['message_received','before_dispatch']);assert.equal(services.length,1);
});
