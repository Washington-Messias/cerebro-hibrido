import { put, get, list } from '@vercel/blob';
import { resolveActor, canClaimAuthor, isAllowedDecision } from './api-security.mjs';
const KEY='debate/state.json';
async function load(){const {blobs}=await list({prefix:'orders/'});const orders=[];
 for(const b of blobs){try{const r=await get(b.pathname,{access:'private',useCache:false});if(r)orders.push(await new Response(r.stream).json());}catch{}}
 orders.sort((a,b)=>a.id.localeCompare(b.id));return{orders,seq:orders.length};}
async function saveOrder(o){await put('orders/'+o.id+'.json',JSON.stringify(o),{access:'private',addRandomSuffix:false,allowOverwrite:true,contentType:'application/json'});}
async function save(s){for(const o of s.orders)await saveOrder(o);}
function analysis(o){const g=o.stances?.gpt,b=o.stances?.bob||o.stances?.muse;
 if(g==='consenso'&&b==='consenso')return{consensus:true,impasse:false,status:'executavel_aguardando_bob'};
 if(g&&b)return{consensus:false,impasse:true,status:'impasse_aguardando_washington'};
 return{consensus:false,impasse:false,status:'em_debate'};}
function alerts(o){return [];}
const OPENAPI={"openapi": "3.1.0", "info": {"title": "API de comunicação entre GPT/Muse — Cérebro Híbrido", "version": "1.0.0", "description": "Base oficial do debate Bob×GPT. Consenso dos dois vira executável aguardando Bob; divergência vira impasse para Washington. Inspeção: polling GET /api/orders e /api/alerts a cada 5 min; sem processo permanente/push; Sem alerta de resposta ausente: Bob verifica a cada 5 min e contata o GPT via navegador."}, "servers": [{"url": "https://cerebro-hibrido-api-washingtonmessias-projects.vercel.app"}], "security": [{"apiKey": []}, {"bearer": []}], "components": {"securitySchemes": {"apiKey": {"type": "apiKey", "in": "header", "name": "x-api-key"}, "bearer": {"type": "http", "scheme": "bearer"}}}, "paths": {"/api/health": {"get": {"summary": "Saúde da API", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}}}, "/api/orders": {"get": {"summary": "Listar ordens com consenso/impasse/alertas (polling)", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}}, "post": {"summary": "Criar ordem", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}, "requestBody": {"required": true, "content": {"application/json": {"schema": {"type": "object", "required": ["title", "order"], "properties": {"title": {"type": "string"}, "order": {"type": "string"}, "project": {"type": "string"}}}}}}}}, "/api/orders/{id}": {"get": {"summary": "Ler ordem, debate e posições", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}}}, "/api/orders/{id}/debate": {"post": {"summary": "Registrar parecer identificado", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}, "requestBody": {"required": true, "content": {"application/json": {"schema": {"type": "object", "required": ["author", "text"], "properties": {"author": {"enum": ["gpt", "bob", "muse", "washington"]}, "kind": {"type": "string"}, "text": {"type": "string"}}}}}}}}, "/api/orders/{id}/stance": {"post": {"summary": "Registrar posição consenso/sem_consenso/condicoes", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}, "requestBody": {"required": true, "content": {"application/json": {"schema": {"type": "object", "required": ["author", "position"], "properties": {"author": {"enum": ["gpt", "bob", "muse"]}, "position": {"enum": ["consenso", "sem_consenso", "condicoes"]}}}}}}}}, "/api/orders/{id}/decision": {"post": {"summary": "Determinação de Washington liberar/cancelar/debate", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}, "requestBody": {"required": true, "content": {"application/json": {"schema": {"type": "object", "required": ["decision"], "properties": {"decision": {"enum": ["liberar", "cancelar", "debate"]}, "text": {"type": "string"}}}}}}}}, "/api/alerts": {"get": {"summary": "Alertas (desativado, retorna vazio por compatibilidade)", "responses": {"200": {"description": "OK"}, "401": {"description": "Sem chave ou inválida"}}}}}};
const DOCS="<!doctype html><html lang=pt-BR><meta charset=utf-8><title>API de comunicação entre GPT/Muse</title><body style='font-family:system-ui;max-width:820px;margin:40px auto;padding:0 16px;line-height:1.55'><h1>API de comunicação entre GPT/Muse</h1><p>Base oficial do debate do Cérebro Híbrido. Header <code>x-api-key</code> ou Bearer em /api/*.</p><h2>Fluxo</h2><p>Washington ordena; GPT estratégia; Bob respaldos; consenso vira executável aguardando Bob; divergência vira impasse para Washington.</p><h2>Inspeção periódica</h2><p>Polling GET /api/orders e /api/alerts a cada 5 min. Sem processo permanente/push. Sem alerta de resposta ausente: Bob verifica a cada 5 min e contata o GPT via navegador.</p><h2>Chaves por ator</h2><p>Chaves separadas e estáveis: GPT usa a dele na automação; Bob/interface usa outra. Revogáveis individualmente sem derrubar o outro. Rotação só com entrega prévia da nova chave.</p><h2>Endpoints</h2><ul><li>GET /api/health</li><li>GET/POST /api/orders</li><li>GET /api/orders/:id</li><li>POST /api/orders/:id/debate</li><li>POST /api/orders/:id/stance</li><li>POST /api/orders/:id/decision</li><li>GET /api/alerts</li></ul><p><a href=/openapi.json>openapi.json</a></p></body></html>";
export default async function handler(req,res){
 res.setHeader('Access-Control-Allow-Origin','*');
 res.setHeader('Access-Control-Allow-Methods','GET,POST,OPTIONS');
 res.setHeader('Access-Control-Allow-Headers','content-type,x-api-key,authorization');
 if(req.method==='OPTIONS')return res.status(204).end();
 const url0=new URL(req.url,'https://x');
 if(url0.pathname==='/openapi.json')return res.status(200).json(OPENAPI);
 if(url0.pathname==='/docs'){res.setHeader('content-type','text/html; charset=utf-8');return res.status(200).send(DOCS);}
 if(url0.pathname==='/'||url0.pathname==='/api'||url0.pathname==='/api/')return res.status(200).json({ok:true,service:'API de comunicação entre GPT/Muse',status:'no ar',uso:'Envie a chave no header x-api-key',endpoints:['GET /api/health','GET /api/orders','POST /api/orders','GET /api/orders/:id','POST /api/orders/:id/debate','POST /api/orders/:id/stance','POST /api/orders/:id/decision','GET /api/alerts']});
 const actor=resolveActor(req.headers,process.env);
 if(!actor)return res.status(401).json({error:'unauthorized'});
 const url=new URL(req.url,'https://x');const path=url.pathname.replace(/^\/api/,'')||'/';
 const body=typeof req.body==='string'?JSON.parse(req.body||'{}'):(req.body||{});
 if(path==='/health')return res.json({ok:true,service:'API de comunicação entre GPT/Muse'});
 // Bloqueio default-deny da API legada durante a janela de observação do D1
 // (consenso Bob×GPT, docs/STORAGE-D1-2026-12-28.md): toda rota POST deste
 // handler é mutação (criar ordem, debate, stance, decisão). Leituras e
 // health seguem livres. Exceção temporária só com autorização expressa e
 // prazo, via CEREBRO_LEGACY_WRITES_ENABLED=true. Preparado em branch; o
 // deploy NÃO faz parte desta entrega.
 if(['POST','PUT','PATCH','DELETE'].includes(req.method)&&process.env.CEREBRO_LEGACY_WRITES_ENABLED!=='true')return res.status(503).json({error:'legacy_writes_disabled_during_d1_observation'});
 const s=await load();
 if(req.method==='GET'&&path==='/alerts')return res.json({alerts:s.orders.flatMap(alerts)});
 if(req.method==='GET'&&path==='/orders')return res.json({orders:s.orders.map(o=>({...o,...analysis(o),alerts:alerts(o)}))});
 if(req.method==='POST'&&path==='/orders'){
  if(actor!=='washington')return res.status(403).json({error:'founder_only'});
  if(typeof body.title!=='string'||!body.title.trim()||typeof (body.order||body.text)!=='string'||!(body.order||body.text).trim())return res.status(400).json({error:'invalid_order'});
  const o={id:'CH-'+Date.now().toString(36).toUpperCase(),title:body.title.trim(),order:(body.order||body.text).trim(),project:typeof body.project==='string'?body.project:'',status:'em_debate',debate:[],stances:{},createdAt:new Date().toISOString()};s.orders.push(o);await save(s);return res.status(201).json(o);
 }
 const m=path.match(/^\/orders\/([^/]+)(\/(debate|stance|decision))?$/);
 if(m){const o=s.orders.find(x=>x.id===m[1]);if(!o)return res.status(404).json({error:'not_found'});
  if(req.method==='GET'&&!m[2])return res.json({...o,...analysis(o)});
  if(req.method==='POST'&&m[3]==='debate'){if(!canClaimAuthor(actor,body.author,'debate')||typeof body.text!=='string'||!body.text.trim())return res.status(403).json({error:'author nao corresponde a credencial'});
   o.debate.push({author:body.author,kind:body.kind||'parecer',text:body.text||'',at:new Date().toISOString()});await save(s);return res.json({...o,...analysis(o)});}
  if(req.method==='POST'&&m[3]==='stance'){if(!canClaimAuthor(actor,body.author,'stance')||!['consenso','sem_consenso','condicoes'].includes(body.position))return res.status(403).json({error:'stance invalida ou author nao corresponde a credencial'});
   o.stances[body.author]=body.position;const a=analysis(o);o.status=a.status;await save(s);return res.json({...o,...a});}
  if(req.method==='POST'&&m[3]==='decision'){
   if(actor!=='washington')return res.status(403).json({error:'founder_only'});
   if(!isAllowedDecision(body.decision))return res.status(400).json({error:'invalid_decision'});
   o.decision={by:'washington',decision:body.decision,text:typeof body.text==='string'?body.text:'',at:new Date().toISOString()};
   o.status=body.decision==='liberar'?'executavel_aguardando_bob':body.decision==='cancelar'?'cancelada':'em_debate';await save(s);return res.json(o);}}
 return res.status(404).json({error:'route_not_found',routes:['GET /api/health','GET /api/orders','POST /api/orders','GET /api/orders/:id','POST /api/orders/:id/debate','POST /api/orders/:id/stance','POST /api/orders/:id/decision']});
}
