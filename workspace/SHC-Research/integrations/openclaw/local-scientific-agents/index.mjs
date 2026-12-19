// Read-only native command. No model prompts, credentials, job submission or code execution.
import fs from 'node:fs/promises';
const STATUS='C:/Users/Public/SHC-Research-AI/workspace/local-scientific-agents-status.json';
const roles=['science','matlab','structural','fluent'];
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const identity=value=>String(value??'').replace(/^telegram:(?:user:)?/,'');
export function authorized(ctx,cfg){
  return (ctx.channelId??ctx.channel)==='telegram'&&ctx.isGroup!==true&&ctx.isAuthorizedSender===true&&
    cfg.authorizedUsers.includes(identity(ctx.senderId))&&cfg.authorizedChats.includes(identity(ctx.from));
}
export async function reply(ctx,cfg,reader=fs.readFile,fetcher=fetch){
  if(!authorized(ctx,cfg))return {text:'Private authorized Telegram account required.'};
  let data;
  try{data=JSON.parse(await reader(STATUS,'utf8'));}catch{return {text:'Local scientific-agent status is unavailable. No new job was submitted.'};}
  if(!uuid.test(data.run_id??'')||!uuid.test(data.prefect_run_id??'')||!Number.isFinite(Date.parse(data.observed_at)))
    return {text:'Recorded scientific-agent status failed validation. No job state is confirmed.'};
  let state='UNVERIFIED';
  try{
    const response=await fetcher('http://127.0.0.1:4200/api/flow_runs/'+data.prefect_run_id,{signal:AbortSignal.timeout(4000),redirect:'error'});
    if(response.ok){const actual=await response.json();if(['SCHEDULED','PENDING','RUNNING','COMPLETED','FAILED','CRASHED','PAUSED','CANCELLED','CANCELLING'].includes(actual.state?.type))state=actual.state.type;}
  }catch{}
  const lines=roles.map(role=>{
    const value=data.role_states?.[role];const allowed=['RUNNING','EXECUTED_PROPOSAL_REQUIRES_SCIENTIFIC_REVIEW','FAILED'];
    return role+': '+(allowed.includes(value)?value:'NOT_RECORDED');
  });
  return {text:`Local scientific team ${data.run_id}\nPrefect job ${data.prefect_run_id}: ${state} (current API observation)\nRole snapshot: ${new Date(data.observed_at).toISOString()}\n${lines.join('\n')}\nModel: local Qwen3:4b; skill-backed proposals. Numerical jobs use Prefect. Physical validation remains open. This command submits no job.`};
}
export function register(api){
  const cfg=api.pluginConfig??{};
  if(!Array.isArray(cfg.authorizedUsers)||!cfg.authorizedUsers.length||!Array.isArray(cfg.authorizedChats)||!cfg.authorizedChats.length)throw Error('Explicit private identities required');
  api.registerCommand({name:'scientific_agents',description:'Verified local scientific-team status; read only',requiresAuth:true,handler:ctx=>reply(ctx,cfg)});
}
export default {id:'shc-local-scientific',name:'SHC local scientific agents',register};
