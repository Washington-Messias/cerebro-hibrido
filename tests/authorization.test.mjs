import { describe, it } from "node:test";
import assert from "node:assert/strict";
import worker from "../cloudflare-ponte/src/index.js";
const env={GPT_KEY:"gpt-secret",BOB_KEY:"bob-secret",FOUNDER_KEY:"founder-secret",DB:{prepare(sql){return {bind(){return this},async first(){return {id:"order-1"}},async all(){return {results:[]}},async run(){return {success:true}}}}}};
async function call(path,key,body={}) { return worker.fetch(new Request("https://example.test"+path,{method:"POST",headers:{"x-api-key":key,"content-type":"application/json"},body:JSON.stringify(body)}),env); }
describe("matriz de autorização no Worker",()=>{
 it("fundador não pode debate nem stance",async()=>{assert.equal((await call("/api/orders/order-1/debate","founder-secret",{text:"x"})).status,403);assert.equal((await call("/api/orders/order-1/stance","founder-secret",{position:"consenso"})).status,403)});
 it("Bob não pode criar ordem nem decisão",async()=>{assert.equal((await call("/api/orders","bob-secret",{title:"x",order:"y"})).status,403);assert.equal((await call("/api/orders/order-1/decision","bob-secret",{decision:"liberar"})).status,403)});
 it("Bob pode debate e stance",async()=>{assert.equal((await call("/api/orders/order-1/debate","bob-secret",{text:"parecer"})).status,200);assert.equal((await call("/api/orders/order-1/stance","bob-secret",{position:"consenso"})).status,200)});
 it("GPT não pode declarar autor Bob",async()=>{assert.equal((await call("/api/orders/order-1/stance","gpt-secret",{author:"bob",position:"consenso"})).status,403)});
});
