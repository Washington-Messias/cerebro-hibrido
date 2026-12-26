import { put, get, list } from '@vercel/blob';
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
function alerts(o){const now=Date.now();const out=[];
 for(const side of ['gpt','bob']){const responded=o.debate.some(d=>d.author===side||(side==='bob'&&d.author==='muse'))||o.stances?.[side]||(side==='bob'&&o.stances?.muse);
  const mins=Math.floor((now-new Date(o.createdAt))/60000);
  if(!responded&&mins>=30&&o.status==='em_debate')out.push({orderId:o.id,side,waitingMinutes:mins,type:'possivel_erro_comunicacao',message:`${side} sem responder há ${mins} minutos`});}
 return out;}
export default async function handler(req,res){
 res.setHeader('Access-Control-Allow-Origin','*');
 res.setHeader('Access-Control-Allow-Methods','GET,POST,OPTIONS');
 res.setHeader('Access-Control-Allow-Headers','content-type,x-api-key,authorization');
 if(req.method==='OPTIONS')return res.status(204).end();
 const url0=new URL(req.url,'https://x');
 if(url0.pathname==='/'||url0.pathname==='/api'||url0.pathname==='/api/')return res.status(200).json({ok:true,service:'API de comunicação entre GPT/Muse',status:'no ar',uso:'Envie a chave no header x-api-key',endpoints:['GET /api/health','GET /api/orders','POST /api/orders','GET /api/orders/:id','POST /api/orders/:id/debate','POST /api/orders/:id/stance','POST /api/orders/:id/decision','GET /api/alerts']});
 const key=req.headers['x-api-key']||(req.headers.authorization||'').replace('Bearer ','');
 if(!process.env.CEREBRO_API_KEY||key!==process.env.CEREBRO_API_KEY)return res.status(401).json({error:'unauthorized'});
 const url=new URL(req.url,'https://x');const path=url.pathname.replace(/^\/api/,'')||'/';
 const body=typeof req.body==='string'?JSON.parse(req.body||'{}'):(req.body||{});
 if(path==='/health')return res.json({ok:true,service:'API de comunicação entre GPT/Muse'});
 const s=await load();
 if(req.method==='GET'&&path==='/alerts')return res.json({alerts:s.orders.flatMap(alerts)});
 if(req.method==='GET'&&path==='/orders')return res.json({orders:s.orders.map(o=>({...o,...analysis(o),alerts:alerts(o)}))});
 if(req.method==='POST'&&path==='/orders'){const o={id:'CH-'+Date.now().toString(36).toUpperCase(),title:body.title||'',order:body.order||body.text||'',project:body.project||'',status:'em_debate',debate:[],stances:{},createdAt:new Date().toISOString()};s.orders.push(o);await save(s);return res.status(201).json(o);}
 const m=path.match(/^\/orders\/([^/]+)(\/(debate|stance|decision))?$/);
 if(m){const o=s.orders.find(x=>x.id===m[1]);if(!o)return res.status(404).json({error:'not_found'});
  if(req.method==='GET'&&!m[2])return res.json({...o,...analysis(o)});
  if(req.method==='POST'&&m[3]==='debate'){if(!['gpt','bob','muse','washington'].includes(body.author))return res.status(400).json({error:'author invalido'});
   o.debate.push({author:body.author,kind:body.kind||'parecer',text:body.text||'',at:new Date().toISOString()});await save(s);return res.json({...o,...analysis(o)});}
  if(req.method==='POST'&&m[3]==='stance'){if(!['gpt','bob','muse'].includes(body.author)||!['consenso','sem_consenso','condicoes'].includes(body.position))return res.status(400).json({error:'stance invalida'});
   o.stances[body.author]=body.position;const a=analysis(o);o.status=a.status;await save(s);return res.json({...o,...a});}
  if(req.method==='POST'&&m[3]==='decision'){o.decision={by:'washington',decision:body.decision||'',text:body.text||'',at:new Date().toISOString()};
   o.status=body.decision==='liberar'?'executavel_aguardando_bob':body.decision==='cancelar'?'cancelada':'em_debate';await save(s);return res.json(o);}}
 return res.status(404).json({error:'route_not_found',routes:['GET /api/health','GET /api/orders','POST /api/orders','GET /api/orders/:id','POST /api/orders/:id/debate','POST /api/orders/:id/stance','POST /api/orders/:id/decision']});
}
