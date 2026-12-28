import { describe, it, before, after } from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { readFileSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import worker from "../cloudflare-ponte/src/index.js";

/** Minimal D1-shaped adapter over a real SQLite database (file-backed). */
function d1Adapter(db) {
  return {
    prepare(sql) {
      let params = [];
      const stmt = {
        bind(...p) { params = p; return stmt; },
        async first() { return db.prepare(sql).get(...params) ?? null; },
        async all() { return { results: db.prepare(sql).all(...params) }; },
        async run() { return db.prepare(sql).run(...params); },
      };
      return stmt;
    },
  };
}

const dir = mkdtempSync(join(tmpdir(), "d1-it-"));
const dbFile = join(dir, "test.sqlite");
let db;
let env;

function openEnv() {
  db = new DatabaseSync(dbFile);
  return {
    GPT_KEY: "gpt-secret",
    BOB_KEY: "bob-secret",
    FOUNDER_KEY: "founder-secret",
    DB: d1Adapter(db),
  };
}

async function call(method, path, key, body, extraHeaders = {}) {
  const headers = { "content-type": "application/json", ...extraHeaders };
  if (key) headers["x-api-key"] = key;
  const res = await worker.fetch(new Request("https://ponte.test" + path, {
    method, headers, body: body === undefined ? undefined : JSON.stringify(body),
  }), env);
  const text = await res.text();
  let parsed = null;
  try { parsed = JSON.parse(text); } catch { /* health/root may be text */ }
  return { status: res.status, body: parsed, text };
}

before(() => {
  env = openEnv();
  const schema = readFileSync(new URL("../cloudflare-ponte/migrations/0001_schema.sql", import.meta.url), "utf8");
  const indexes = readFileSync(new URL("../cloudflare-ponte/migrations/0002_query_indexes.sql", import.meta.url), "utf8");
  db.exec(schema);
  db.exec(indexes);
});

after(() => { db.close(); rmSync(dir, { recursive: true, force: true }); });

describe("API com storage D1 (integração descartável)", () => {
  let orderId;

  it("health é público e declara o storage", async () => {
    const r = await call("GET", "/health", null);
    assert.equal(r.status, 200);
    assert.equal(r.body.storage, "cloudflare-d1");
  });

  it("sem chave e chave errada recebem 401; chave reutilizada entre papéis falha fechada", async () => {
    assert.equal((await call("GET", "/api/orders", null)).status, 401);
    assert.equal((await call("GET", "/api/orders", "wrong")).status, 401);
    const ambiguous = { ...env, FOUNDER_KEY: env.BOB_KEY };
    const res = await worker.fetch(new Request("https://ponte.test/api/orders", { headers: { "x-api-key": "bob-secret" } }), ambiguous);
    assert.equal(res.status, 401);
  });

  it("só o fundador cria ordem (GPT e Bob: 403 founder_only)", async () => {
    assert.equal((await call("POST", "/api/orders", "gpt-secret", { title: "x", order: "y" })).status, 403);
    assert.equal((await call("POST", "/api/orders", "bob-secret", { title: "x", order: "y" })).status, 403);
    const ok = await call("POST", "/api/orders", "founder-secret", { title: "Ordem de integração", order: "Testar storage D1", project: "cerebro-hibrido" });
    assert.equal(ok.status, 201);
    assert.equal(ok.body.status, "em_debate");
    assert.equal(ok.body.order, "Testar storage D1");
    orderId = ok.body.id;
  });

  it("criação com Idempotency-Key repetida não duplica; mesma chave com corpo diferente dá 409", async () => {
    const h = { "idempotency-key": "create-123" };
    const a = await call("POST", "/api/orders", "founder-secret", { title: "Idempotente", order: "uma só" }, h);
    const b = await call("POST", "/api/orders", "founder-secret", { title: "Idempotente", order: "uma só" }, h);
    assert.equal(a.status, 201);
    assert.equal(b.status, 201);
    assert.equal(a.body.id, b.body.id);
    const conflict = await call("POST", "/api/orders", "founder-secret", { title: "Outra", order: "diferente" }, h);
    assert.equal(conflict.status, 409);
    const n = db.prepare("SELECT COUNT(*) n FROM orders WHERE title='Idempotente'").get().n;
    assert.equal(n, 1);
  });

  it("debate: Bob e GPT registram os próprios; autor trocado e fundador recebem 403", async () => {
    const bob = await call("POST", `/api/orders/${orderId}/debate`, "bob-secret", { author: "bob", kind: "parecer", text: "Parecer do Bob" });
    assert.equal(bob.status, 200);
    assert.equal(bob.body.debate.at(-1).text, "Parecer do Bob");
    assert.equal((await call("POST", `/api/orders/${orderId}/debate`, "gpt-secret", { author: "bob", text: "spoof" })).status, 403);
    assert.equal((await call("POST", `/api/orders/${orderId}/debate`, "founder-secret", { author: "washington", text: "fundador não debate" })).status, 403);
    const gpt = await call("POST", `/api/orders/${orderId}/debate`, "gpt-secret", { author: "gpt", kind: "parecer", text: "Parecer do GPT" });
    assert.equal(gpt.status, 200);
    assert.equal(gpt.body.debate.length, 2);
  });

  it("stance dos dois vira consenso; repetição idempotente não duplica", async () => {
    const h = { "idempotency-key": "stance-bob-1" };
    assert.equal((await call("POST", `/api/orders/${orderId}/stance`, "bob-secret", { author: "bob", position: "consenso" }, h)).status, 200);
    assert.equal((await call("POST", `/api/orders/${orderId}/stance`, "bob-secret", { author: "bob", position: "consenso" }, h)).status, 200);
    const rows = db.prepare("SELECT COUNT(*) n FROM stances WHERE order_id=? AND author='bob'").get(orderId).n;
    assert.equal(rows, 1);
    const gpt = await call("POST", `/api/orders/${orderId}/stance`, "gpt-secret", { author: "gpt", position: "consenso" });
    assert.equal(gpt.status, 200);
    assert.equal(gpt.body.consensus, true);
    assert.equal(gpt.body.status, "executavel_aguardando_bob");
    assert.equal((await call("POST", `/api/orders/${orderId}/stance`, "founder-secret", { position: "consenso" })).status, 403);
  });

  it("decisão: só fundador, enum validado, fica persistida e legível", async () => {
    assert.equal((await call("POST", `/api/orders/${orderId}/decision`, "bob-secret", { decision: "liberar" })).status, 403);
    assert.equal((await call("POST", `/api/orders/${orderId}/decision`, "founder-secret", { decision: "explodir" })).status, 400);
    const ok = await call("POST", `/api/orders/${orderId}/decision`, "founder-secret", { decision: "liberar", text: "pode seguir" });
    assert.equal(ok.status, 200);
    assert.equal(ok.body.decision.by, "washington");
    assert.equal(ok.body.decision.decision, "liberar");
    const read = await call("GET", `/api/orders/${orderId}`, "bob-secret");
    assert.equal(read.status, 200);
    assert.equal(read.body.decision.text, "pode seguir");
    assert.equal(read.body.debate.length, 2);
  });

  it("ordem inexistente retorna 404 e lista declara o storage", async () => {
    assert.equal((await call("GET", "/api/orders/CH-INEXISTENTE", "bob-secret")).status, 404);
    const list = await call("GET", "/api/orders", "founder-secret");
    assert.equal(list.status, 200);
    assert.equal(list.body.storage, "cloudflare-d1");
    assert.ok(list.body.orders.length >= 2);
  });

  it("registros sobrevivem ao fechar e reabrir o banco (sem perda)", async () => {
    db.close();
    env = openEnv();
    const read = await call("GET", `/api/orders/${orderId}`, "gpt-secret");
    assert.equal(read.status, 200);
    assert.equal(read.body.title, "Ordem de integração");
    assert.equal(read.body.debate.length, 2);
    assert.equal(read.body.decision.decision, "liberar");
    const audit = db.prepare("SELECT COUNT(*) n FROM audit_log").get().n;
    assert.ok(audit >= 4);
  });
});
