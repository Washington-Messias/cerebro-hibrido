
const API="https://cerebro-hibrido-api-washingtonmessias-projects.vercel.app";
function identity(req,env){const k=req.headers.get("x-api-key")||(req.headers.get("authorization")||"").replace(/^Bearer /i,"");
 if(k&&env.GPT_KEY&&k===env.GPT_KEY)return"gpt"; if(k&&env.MCP_KEY&&k===env.MCP_KEY)return"gpt"; if(k&&env.BOB_KEY&&k===env.BOB_KEY)return"bob";
 if(k&&env.FOUNDER_KEY&&k===env.FOUNDER_KEY)return"washington"; return null;}
function upstreamKey(who,env){if(who==="washington")return env.FOUNDER_KEY||"";if(who==="bob")return env.BOB_KEY||"";if(who==="gpt")return env.GPT_KEY||"";return "";}
const json=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{"content-type":"application/json"}});
async function sync(env){const r=await fetch(API+"/api/orders",{headers:{"x-api-key":env.BOB_KEY||""}});
 if(!r.ok)throw new Error("API "+r.status);const data=await r.json();const orders=data.orders||data;
 for(const o of orders){await env.DB.prepare("INSERT INTO orders(id,title,order_text,project,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET status=excluded.status,updated_at=excluded.updated_at")
  .bind(o.id,o.title||"",o.order||o.order_text||"",o.project||"",o.status||"",o.createdAt||o.created_at||"",o.updatedAt||o.updated_at||"").run();}
 await env.DB.prepare("INSERT INTO api_sync_state(id,last_sync_at,last_status,detail) VALUES(1,datetime('now'),'ok',?) ON CONFLICT(id) DO UPDATE SET last_sync_at=datetime('now'),last_status='ok',detail=excluded.detail").bind(String(orders.length)).run();
 return orders.length;}
export default{async fetch(req,env){const u=new URL(req.url);
 if(u.pathname==="/"){return new Response(`<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>Cérebro Híbrido — Ponte</title><body style="font-family:system-ui;margin:20px"><h1>Cérebro Híbrido — Ponte de comunicação</h1><p>Entrada e saída do debate GPT × Bob/Muse. Use a API autenticada.</p><p><a href="/health">health</a></p>`,{headers:{"content-type":"text/html;charset=utf-8"}});}
 if(u.pathname==="/health")return json({ok:true,service:"cerebro-hibrido-ponte"});
 const who=identity(req,env);if(!who)return json({error:"unauthorized"},401);
 if(u.pathname==="/api/sync"&&req.method==="POST"){try{return json({ok:true,synced:await sync(env)});}catch(e){return json({error:String(e.message||e)},502);}}
 if(u.pathname==="/api/orders"){const {results}=await env.DB.prepare("SELECT * FROM orders ORDER BY created_at DESC").all();return json({orders:results});}
 if(u.pathname==="/api/alerts"){const {results}=await env.DB.prepare("SELECT * FROM alerts WHERE status='open' ORDER BY created_at DESC").all();return json({alerts:results});}
 const g=u.pathname.match(/^\/api\/orders\/([^/]+)$/);
 if(g&&req.method==="GET"){const up=await fetch(`${API}/api/orders/${g[1]}`,{headers:{"x-api-key":upstreamKey(who,env)}});return json(await up.json().catch(()=>({})),up.status);}
 const m=u.pathname.match(/^\/api\/orders\/([^/]+)\/(debate|stance|decision)$/);
 if(m&&req.method==="POST"){const b=await req.json().catch(()=>({}));
  if(b.author&&b.author!==who&&!(who==="bob"&&b.author==="muse"))return json({error:"spoofing bloqueado"},403);
  if(m[2]==="decision"&&who!=="washington")return json({error:"decisão só de Washington"},403);
  if(m[2]==="decision"&&!['liberar','cancelar','debate'].includes(b.decision))return json({error:"decisão inválida"},400);
  const idem=req.headers.get("idempotency-key");
  if(idem){const seen=await env.DB.prepare("SELECT response FROM idempotency_keys WHERE key=?").bind(idem).first();if(seen)return json(JSON.parse(seen.response));}
  const upstream=await fetch(`${API}/api/orders/${m[1]}/${m[2]}`,{method:"POST",headers:{"content-type":"application/json","x-api-key":upstreamKey(who,env)},body:JSON.stringify({...b,...(m[2]==="decision"?{}:{author:who})})});
  const out=await upstream.json().catch(()=>({})); 
  if(idem)await env.DB.prepare("INSERT OR IGNORE INTO idempotency_keys VALUES(?,?,datetime('now'))").bind(idem,JSON.stringify(out)).run();
  await env.DB.prepare("INSERT INTO audit_log(event,actor,detail,created_at) VALUES(?,?,?,datetime('now'))").bind(m[2],who,m[1]).run();
  return json(out,upstream.status);}
 return json({error:"not found"},404);},
 async scheduled(event,env){try{await sync(env);}catch(e){await env.DB.prepare("INSERT INTO alerts(id,alert_type,message_text,status,created_at) VALUES(?,?,?,?,datetime('now'))").bind(crypto.randomUUID(),"sync_failure",String(e.message||e),"open").run();}}};
