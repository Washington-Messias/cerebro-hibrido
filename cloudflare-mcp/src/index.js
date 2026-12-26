import { OAuthProvider } from "@cloudflare/workers-oauth-provider";
const READ="cerebro:read", WRITE="cerebro:write";
async function ponte(env,path,init={}){const r=await fetch(new URL(path,env.PONTE_BASE_URL),{...init,headers:{"content-type":"application/json","x-api-key":env.MCP_KEY,...(init.headers||{})}});
 const raw=await r.text();let d=raw;try{d=raw?JSON.parse(raw):null;}catch{}
 if(!r.ok)throw new Error("Ponte respondeu HTTP "+r.status+": "+raw.slice(0,800));return d;}
const TOOLS=[
 {name:"listar_ordens_pendentes",title:"Listar ordens",description:"Ordens do debate GPT x Bob/Muse via ponte; selecione pendentes pelo status.",inputSchema:{type:"object",properties:{}},annotations:{readOnlyHint:true,destructiveHint:false,openWorldHint:true},scope:READ,run:(e)=>ponte(e,"/api/orders")},
 {name:"obter_ordem_e_debate",title:"Obter ordem e debate",description:"Ordem, debate e posições pelo ID exato.",inputSchema:{type:"object",properties:{id:{type:"string"}},required:["id"]},annotations:{readOnlyHint:true,destructiveHint:false,openWorldHint:true},scope:READ,run:(e,a)=>ponte(e,"/api/orders/"+encodeURIComponent(a.id))},
 {name:"registrar_parecer_gpt",title:"Registrar parecer do GPT",description:"Parecer do GPT; author fixo gpt. Nunca decisão de Washington.",inputSchema:{type:"object",properties:{id:{type:"string"},text:{type:"string"},kind:{type:"string"}},required:["id","text"]},annotations:{readOnlyHint:false,destructiveHint:false,openWorldHint:true},scope:WRITE,run:(e,a)=>ponte(e,"/api/orders/"+encodeURIComponent(a.id)+"/debate",{method:"POST",body:JSON.stringify({author:"gpt",text:String(a.text).slice(0,20000),...(a.kind?{kind:String(a.kind).slice(0,80)}:{})})})},
 {name:"registrar_posicao_gpt",title:"Registrar posição do GPT",description:"consenso, sem_consenso ou condicoes. Não é aprovação do fundador.",inputSchema:{type:"object",properties:{id:{type:"string"},position:{type:"string",enum:["consenso","sem_consenso","condicoes"]}},required:["id","position"]},annotations:{readOnlyHint:false,destructiveHint:false,openWorldHint:true},scope:WRITE,run:(e,a)=>ponte(e,"/api/orders/"+encodeURIComponent(a.id)+"/stance",{method:"POST",body:JSON.stringify({author:"gpt",position:a.position})})},
 {name:"listar_alertas",title:"Listar alertas",description:"Alertas de comunicação (erro após 35 min sem resposta).",inputSchema:{type:"object",properties:{}},annotations:{readOnlyHint:true,destructiveHint:false,openWorldHint:true},scope:READ,run:(e)=>ponte(e,"/api/alerts")}];
const rpc=(id,result)=>Response.json({jsonrpc:"2.0",id,result});
const rpcErr=(id,code,message)=>Response.json({jsonrpc:"2.0",id,error:{code,message}});
async function mcpFetch(req,env,ctx){if(req.method!=="POST")return new Response("Method not allowed",{status:405});
 const msg=await req.json().catch(()=>null);if(!msg)return rpcErr(null,-32700,"Parse error");
 const scopes=ctx?.props?.scopes||[];
 if(msg.method==="initialize")return rpc(msg.id,{protocolVersion:msg.params?.protocolVersion||"2025-03-26",capabilities:{tools:{}},serverInfo:{name:"cerebro-hibrido-gpt-muse",version:"0.2.0"}});
 if(msg.method==="notifications/initialized")return new Response(null,{status:202});
 if(msg.method==="ping")return rpc(msg.id,{});
 if(msg.method==="tools/list")return rpc(msg.id,{tools:TOOLS.map(({run,scope,...t})=>t)});
 if(msg.method==="tools/call"){const t=TOOLS.find(x=>x.name===msg.params?.name);if(!t)return rpcErr(msg.id,-32602,"Ferramenta desconhecida");
  if(!scopes.includes(t.scope))return rpc(msg.id,{content:[{type:"text",text:"Escopo insuficiente: "+t.scope}],isError:true});
  try{const d=await t.run(env,msg.params?.arguments||{});return rpc(msg.id,{content:[{type:"text",text:JSON.stringify(d,null,2)}]});}
  catch(e){return rpc(msg.id,{content:[{type:"text",text:String(e.message||e)}],isError:true});}}
 return rpcErr(msg.id,-32601,"Método não suportado");}
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const defaultHandler={async fetch(req,env){const u=new URL(req.url);
 if(u.pathname==="/health")return Response.json({ok:true,service:"cerebro-hibrido-chatgpt-mcp",version:"0.2.0"});
 if(u.pathname==="/"){return new Response(`<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>Cérebro Híbrido MCP</title><body style="font-family:system-ui;margin:20px"><h1>Cérebro Híbrido — MCP para ChatGPT</h1><p>Conecte no ChatGPT com a URL terminada em <code>/mcp</code>. Autenticação OAuth; decisão só de Washington.</p>`,{headers:{"content-type":"text/html;charset=utf-8"}});}
 if(u.pathname==="/authorize"&&req.method==="GET"){let info;try{info=await env.OAUTH_PROVIDER.parseAuthRequest(req);}catch{return new Response("Requisição OAuth inválida",{status:400});}
  const client=await env.OAUTH_PROVIDER.lookupClient(info.clientId).catch(()=>null);
  const q=u.searchParams.toString();
  return new Response(`<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>Autorizar Cérebro Híbrido</title><body style="font-family:system-ui;margin:20px;max-width:480px"><h1>Autorizar acesso do GPT</h1><p>Cliente: <b>${esc(client?.clientName||info.clientId)}</b></p><p>Escopos: ${esc((info.scope||[]).join(", ")||READ+", "+WRITE)}</p><p>O GPT poderá ler ordens/alertas e registrar parecer/posição como GPT. <b>Não</b> poderá decidir como Washington.</p><form method="POST" action="/authorize?${esc(q)}"><label>Senha do fundador<br><input type="password" name="founder_password" required style="width:100%;padding:10px"></label><br><br><button style="padding:12px 20px">Autorizar</button></form>`,{headers:{"content-type":"text/html;charset=utf-8"}});}
 if(u.pathname==="/authorize"&&req.method==="POST"){const form=await req.formData();
  if(!env.FOUNDER_PASSWORD||form.get("founder_password")!==env.FOUNDER_PASSWORD)return new Response("Senha do fundador incorreta",{status:403});
  let info;try{info=await env.OAUTH_PROVIDER.parseAuthRequest(req);}catch{return new Response("Requisição OAuth inválida",{status:400});}
  const granted=(info.scope&&info.scope.length?info.scope:[READ,WRITE]).filter(x=>[READ,WRITE].includes(x));
  const {redirectTo}=await env.OAUTH_PROVIDER.completeAuthorization({request:info,userId:"washington",metadata:{client:info.clientId},scope:granted,props:{userId:"washington",scopes:granted}});
  return Response.redirect(redirectTo,302);}
 return new Response("Not found",{status:404});}};
export default new OAuthProvider({apiRoute:"/mcp",apiHandler:{fetch:mcpFetch},defaultHandler,
 authorizeEndpoint:"/authorize",tokenEndpoint:"/oauth/token",clientRegistrationEndpoint:"/oauth/register",
 scopesSupported:[READ,WRITE],requiredScopes:[READ],
 resourceMetadata:{resource:"https://cerebro-hibrido-chatgpt-mcp.washingtonmessias67.workers.dev/mcp",
 authorization_servers:["https://cerebro-hibrido-chatgpt-mcp.washingtonmessias67.workers.dev"],
 scopes_supported:[READ,WRITE],resource_name:"Cérebro Híbrido MCP"}});
