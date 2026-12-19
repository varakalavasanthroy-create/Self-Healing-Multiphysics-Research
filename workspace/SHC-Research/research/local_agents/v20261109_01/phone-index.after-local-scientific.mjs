// OpenClaw 2026.10.9 typed hooks/commands, inspected against installed contracts.
// No polling consumer, bot-token reads, provider routing, model call or solver.
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';

const BASE='http://127.0.0.1:20131';
const LIMIT=20*1024*1024;
export function numericIdentity(value){
  const s=String(value??'').replace(/^telegram:(?:user:)?/,'');
  return /^[1-9][0-9]{3,19}$/.test(s)?s:null;
}
export function authorizedIdentity(event,ctx,cfg){
  if((ctx.channelId??event.channel)!=='telegram'||event.isGroup===true)return null;
  const sender=numericIdentity(event.senderId??ctx.senderId);
  const chat=numericIdentity(ctx.conversationId);
  if(!sender||!chat||!cfg.authorizedUsers.includes(sender)||!cfg.authorizedChats.includes(chat))return null;
  return {sender,chat,account:ctx.accountId??'default'};
}
export async function verifiedMedia(file,root){
  const resolved=await fs.realpath(file),allowed=await fs.realpath(root);
  const relative=path.relative(allowed,resolved);
  if(!relative||relative.startsWith('..')||path.isAbsolute(relative))throw Error('Media path escapes staged inbound root');
  const stat=await fs.stat(resolved);
  if(!stat.isFile()||stat.size<=0||stat.size>LIMIT)throw Error('Media byte limit/type rejected');
  return fs.readFile(resolved);
}

export function register(api){
  const cfg=api.pluginConfig??{};
  if(!cfg.authorizedUsers?.length||!cfg.authorizedChats?.length||!cfg.keyFile)throw Error('Explicit private sender/chat/key configuration required');
  const cache=new Map(),queue=[];let timer,active=null,stopped=false;
  const mediaRoot=cfg.mediaRoot??path.join(os.homedir(),'.openclaw','media','inbound');
  async function call(route,data,timeout=5000){
    const secret=(await fs.readFile(cfg.keyFile,'utf8')).trim();
    if(!/^[A-Za-z0-9_-]{32,100}$/.test(secret))throw Error('Invalid local bridge key');
    const response=await fetch(BASE+route,{method:data?'POST':'GET',headers:{Authorization:'Bearer '+secret,'Content-Type':'application/json'},
      body:data?JSON.stringify(data):undefined,signal:AbortSignal.timeout(timeout)});
    if(!response.ok)throw Error('Local bridge rejected operation: '+response.status);
    return response.json();
  }
  const key=(id,message)=>id.account+':'+id.chat+':'+message;
  async function pump(){
    if(stopped||active||!queue.length)return;
    const item=queue.shift();
    active=(async()=>{
      try{
        const bytes=await verifiedMedia(item.media.path,mediaRoot);
        const mime=item.media.contentType;
        const extension=bytes.subarray(0,5).toString()==='%PDF-'?'pdf':bytes.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))?'png':
          bytes[0]===255&&bytes[1]===216&&bytes[2]===255?'jpg':null;
        if(!extension)throw Error('Supported PDF/PNG/JPEG media type required');
        if(mime&&mime!=='application/octet-stream'&&!({'pdf':['application/pdf'],'png':['image/png'],'jpg':['image/jpeg']}[extension].includes(mime)))throw Error('Declared media type disagrees with content');
        const stored=await call('/attachment',{filename:`telegram_${item.message}_${item.index}.${extension}`,
          data_base64:bytes.toString('base64'),sender_id:item.id.sender,chat_id:item.id.chat,
          message_id:item.message,attachment_index:item.index},70000);
        if(stored.status!=='STORED_AND_CONTENT_VERIFIED')throw Error('Storage/content validation not yet confirmed');
        api.logger.info('[shc-phone] staged attachment storage confirmed; scientific review remains separate');
      }catch{
        // Do not falsely acknowledge a failed file. The ordinary instruction receipt is separate.
        api.logger.warn('[shc-phone] attachment storage unconfirmed; no automatic retry or file-received claim');
        try{await call('/attachment-problem',{sender_id:item.id.sender,chat_id:item.id.chat,message_id:item.message,attachment_index:item.index});}catch{}
      }
    })();
    try{await active;}finally{active=null;}
  }
  api.registerService({id:'shc-phone-staged-media',start(){stopped=false;timer=setInterval(()=>void pump(),1000);},
    async stop(){stopped=true;clearInterval(timer);queue.length=0;if(active)await active;}});
  api.on('message_received',async(event,ctx)=>{
    const id=authorizedIdentity(event,ctx,cfg);
    const ownerMetadata=[event.senderId,ctx.senderId,event.from,ctx.conversationId].some(v=>cfg.authorizedUsers.includes(String(v??'').split(':').at(-1)));
    if(ctx.channelId==='telegram'&&ownerMetadata)api.logger.info('[shc-phone] inbound-metadata '+JSON.stringify({
      channel:ctx.channelId,account:ctx.accountId,senderId:event.senderId,contextSenderId:ctx.senderId,
      conversationId:ctx.conversationId,messageId:event.messageId??ctx.messageId,authorized:Boolean(id),
      mediaStagingPending:Boolean(event.mediaStagingPending),stagedMediaCount:event.media?.length??0}));
    if(!id)return;
    const message=String(event.messageId??ctx.messageId??'');if(!/^[0-9]{1,20}$/.test(message))return;
    // Leave native status/system/job commands to their supported handlers.
    if(/^\/(status|system|job|context|scientific_agents)(?:@\w+)?(?:\s|$)/i.test(event.content))return;
    const hasMedia=Boolean(event.mediaStagingPending||event.media?.length||event.originalMedia?.length);
    const result=await call('/instruction',{schema_version:1,channel:'telegram',account:id.account,
      sender_id:id.sender,chat_id:id.chat,message_id:message,content:event.content??'',has_media:hasMedia});
    cache.set(key(id,message),{result,at:Date.now()});
    for(const [k,v] of cache)if(Date.now()-v.at>600000||cache.size>500)cache.delete(k);
    // Only trusted, already-staged paths. Never originalMedia.path or remote URLs.
    for(const [index,media] of (event.media??[]).entries()){
      if(index>=3||queue.length>=30)break;
      if(media.path)queue.push({id,message,index,media});
    }
  },{timeoutMs:10000});
  api.on('before_dispatch',async(event,ctx)=>{
    if((ctx.channelId??event.channel)!=='telegram')return;
    const id=authorizedIdentity(event,ctx,cfg);
    if(!id)return {handled:true}; // No model fallback for unapproved identity/group.
    if(/^\/(status|system|job|context|scientific_agents)(?:@\w+)?(?:\s|$)/i.test(event.content))return;
    if(/^\/research_/i.test(event.content))return {handled:true,text:'Unsupported command spelling. Use /research health (with a space), /research analyze, or /research baseline. This misspelled command did not submit a scientific job.'};
    const message=String(event.messageId??ctx.messageId??'');
    let receipt=cache.get(key(id,message));
    let recovered=false;
    // Hook order/cache loss must not lose an approved command. The bridge
    // validates identity and deduplicates the original Telegram message ID.
    if(!receipt&&/^[0-9]{1,20}$/.test(message)&&/^\/research(?:@\w+)?\s+(health|baseline|analyze)\s*$/i.test(event.content)){
      try{
        const result=await call('/instruction',{schema_version:1,channel:'telegram',account:id.account,
          sender_id:id.sender,chat_id:id.chat,message_id:message,content:event.content,has_media:false});
        receipt={result,at:Date.now()};cache.set(key(id,message),receipt);recovered=true;
      }catch{api.logger.warn('[shc-phone] approved-command receipt reconciliation failed; no job confirmation');}
    }
    if(!receipt)return {handled:true,text:'Channel metadata receipt is not yet verified. No scientific job is confirmed; check /system.'};
    if(receipt.result.duplicate&&!recovered)return {handled:true};
    return {handled:true,text:receipt.result.acknowledgement+' Receipt ID: '+receipt.result.id};
  });
  api.registerCommand({name:'system',description:'Verified desktop services, worker and resource observations',requiresAuth:true,
    handler:async ctx=>{
      const id=authorizedIdentity({}, {channelId:ctx.channelId??ctx.channel,conversationId:ctx.from,senderId:ctx.senderId,accountId:ctx.accountId},cfg);
      if(!ctx.isAuthorizedSender||!id)return {text:'Private authorized account required.'};
      const d=await call('/system');
      const services=Object.entries(d.services??{}).map(([n,s])=>`${n}: ${s.status}`).join('\n');
      return {text:`Observed ${d.observed_at}\n${services}\nPrefect worker: ${d.prefect_workers?.status}\nRAM ${(d.available_ram_bytes/2**30).toFixed(1)} GiB; disk ${(d.free_disk_bytes/2**30).toFixed(1)} GiB.\nProcess presence is not a running-simulation claim.`};
    }});
  api.registerCommand({name:'job',description:'Actual Prefect state for your confirmed job ID',acceptsArgs:true,requiresAuth:true,
    handler:async ctx=>{
      const id=authorizedIdentity({}, {channelId:ctx.channelId??ctx.channel,conversationId:ctx.from,senderId:ctx.senderId,accountId:ctx.accountId},cfg);
      const job=String(ctx.args??'').trim();
      if(!ctx.isAuthorizedSender||!id||! /^[0-9a-f-]{36}$/.test(job))return {text:'Use /job <your confirmed UUID> from the authorized private account.'};
      const d=await call('/job',{sender_id:id.sender,chat_id:id.chat,job_id:job});
      return {text:`Job ${d.job_id}: ${d.state}. Start: ${d.start_time??'not started'}. End: ${d.end_time??'not ended'}. Source: actual Prefect API.`};
    }});
}
export default {id:'shc-phone-research',name:'SHC authorized phone research',register};
