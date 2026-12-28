import test from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";
import worker from "../cloudflare-ponte/src/index.js";

function d1(db) {
  return { prepare(sql) {
    let args=[];
    const s={bind(...v){args=v;return s;},async first(){return db.prepare(sql).get(...args)??null;},
      async all(){return {results:db.prepare(sql).all(...args)};},async run(){return db.prepare(sql).run(...args);}};
    return s;
  }};
}
const db = new DatabaseSync(":memory:");
db.exec(readFileSync(new URL("../cloudflare-ponte/migrations/0001_schema.sql", import.meta.url),"utf8"));
const env={GPT_KEY:"gpt-test",BOB_KEY:"bob-test",FOUNDER_KEY:"founder-test",
  CEREBRO_ALLOWED_ORIGINS:"https://space.example.test",DB:d1(db)};
async function call(method,path,key,body) {
  const headers={"content-type":"application/json"}; if(key) headers["x-api-key"]=key;
  const r=await worker.fetch(new Request("https://worker.test"+path,{method,headers,
    body:body===undefined?undefined:JSON.stringify(body)}),env);
  return {status:r.status,body:await r.json()};
}
async function order() {
  const r=await call("POST","/api/orders",env.FOUNDER_KEY,{title:"regression",order:"test"});
  assert.equal(r.status,201); return r.body.id;
}

test("novo parecer depois do consenso invalida consenso anterior",async()=>{
  const id=await order();
  await call("POST",`/api/orders/${id}/stance`,env.GPT_KEY,{author:"gpt",position:"consenso"});
  let r=await call("POST",`/api/orders/${id}/stance`,env.BOB_KEY,{author:"bob",position:"consenso"});
  assert.equal(r.body.consensus,true);
  r=await call("POST",`/api/orders/${id}/debate`,env.BOB_KEY,{author:"bob",text:"parecer novo"});
  assert.equal(r.body.consensus,false); assert.equal(r.body.status,"em_debate");
  assert.equal(db.prepare("SELECT COUNT(*) n FROM stances WHERE order_id=?").get(id).n,2);
});

test("posição antiga não volta a valer após novo parecer",async()=>{
  const id=await order();
  await call("POST",`/api/orders/${id}/stance`,env.GPT_KEY,{author:"gpt",position:"consenso"});
  await call("POST",`/api/orders/${id}/stance`,env.BOB_KEY,{author:"bob",position:"consenso"});
  await call("POST",`/api/orders/${id}/debate`,env.GPT_KEY,{author:"gpt",text:"novo parecer"});
  let r=await call("GET",`/api/orders/${id}`,env.BOB_KEY);
  assert.equal(r.body.consensus,false); assert.equal(r.body.status,"em_debate");
  r=await call("POST",`/api/orders/${id}/stance`,env.BOB_KEY,{author:"bob",position:"consenso"});
  assert.equal(r.body.consensus,false);
  r=await call("POST",`/api/orders/${id}/stance`,env.GPT_KEY,{author:"gpt",position:"consenso"});
  assert.equal(r.body.consensus,true);
});

test("parecer tardio não ressuscita ordem cancelada (adaptação Bob ao pacote)",async()=>{
  const id=await order();
  let r=await call("POST",`/api/orders/${id}/decision`,env.FOUNDER_KEY,{decision:"cancelar",text:"encerra"});
  assert.equal(r.body.status,"cancelada");
  r=await call("POST",`/api/orders/${id}/debate`,env.BOB_KEY,{author:"bob",text:"parecer tardio"});
  assert.equal(r.body.status,"cancelada");
  assert.equal(db.prepare("SELECT status FROM orders WHERE id=?").get(id).status,"cancelada");
});

test("CORS permite apenas origem única configurada e bloqueia preflight alheio",async()=>{
  let r=await worker.fetch(new Request("https://worker.test/api/health",{headers:{origin:"https://space.example.test"}}),env);
  assert.equal(r.headers.get("access-control-allow-origin"),"https://space.example.test");
  r=await worker.fetch(new Request("https://worker.test/api/health",{headers:{origin:"https://evil.example"}}),env);
  assert.equal(r.headers.get("access-control-allow-origin"),null);
  r=await worker.fetch(new Request("https://worker.test/api/orders",{method:"OPTIONS",headers:{origin:"https://evil.example"}}),env);
  assert.equal(r.status,403);
});
