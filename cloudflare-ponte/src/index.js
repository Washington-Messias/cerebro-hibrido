/**
 * Cérebro Híbrido — API de comunicação com storage canônico em Cloudflare D1.
 *
 * Adaptado do pacote "gargalos" (GPT, 28/12/2026) ao código real:
 * - A Vercel Blob NÃO é mais usada por este Worker; o D1 é a fonte oficial.
 * - A API Vercel legada (api/index.js) permanece intocada nesta branch até a
 *   estabilização; ela não é "stateless" nem proxy — ver docs/STORAGE-D1-2026-12-28.md.
 * - Identidade é derivada exclusivamente da credencial, no servidor.
 * - Respostas preservam o formato consumido pela interface e pelo bridge_client:
 *   order/order_text, createdAt/created_at, debate[{author,kind,text,at}],
 *   stances{autor:posicao}, decision{by,decision,text,at}.
 */

const json = (body, status = 200, extraHeaders = {}) => new Response(
  JSON.stringify(body),
  { status, headers: { "content-type": "application/json; charset=utf-8", ...extraHeaders } },
);

const ALLOWED_DECISIONS = new Set(["liberar", "cancelar", "debate"]);
const ALLOWED_STANCES = new Set(["consenso", "sem_consenso", "condicoes"]);
const MAX_TEXT = 20_000;

function constantTimeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || !a || !b || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

/** Return exactly one server-authenticated actor; credential reuse fails closed. */
export function resolveActor(req, env) {
  const key = req.headers.get("x-api-key") || (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  if (!key) return null;
  const matches = new Set();
  if (constantTimeEqual(key, env.CEREBRO_API_KEY_GPT || env.GPT_KEY || "")) matches.add("gpt");
  if (constantTimeEqual(key, env.CEREBRO_API_KEY_BOB || env.BOB_KEY || "")) matches.add("bob");
  if (constantTimeEqual(key, env.CEREBRO_API_KEY_FOUNDER || env.FOUNDER_KEY || "")) matches.add("washington");
  // MCP_KEY is an additional credential for the same GPT actor.
  if (constantTimeEqual(key, env.MCP_KEY || "")) matches.add("gpt");
  return matches.size === 1 ? [...matches][0] : null;
}

function claimedAuthor(actor, claimed, action) {
  if (action === "debate" || action === "stance") {
    if (actor === "gpt") return !claimed || claimed === "gpt" ? "gpt" : null;
    if (actor === "bob") return !claimed || claimed === "bob" || claimed === "muse" ? (claimed || "bob") : null;
  }
  return null;
}

function cleanText(value, max = MAX_TEXT) {
  return typeof value === "string" && value.trim() && value.length <= max ? value.trim() : null;
}

function corsHeaders(req, env) {
  // Fail closed. Configure exactly one real Space origin after founder verification.
  const origin = req.headers.get("origin") || "";
  const configured = typeof env.CEREBRO_ALLOWED_ORIGINS === "string"
    ? env.CEREBRO_ALLOWED_ORIGINS.trim() : "";
  const allowed = configured ? configured.split(",").map(x => x.trim()).filter(Boolean) : [];
  const allowOrigin = origin && allowed.length === 1 && allowed[0] === origin ? origin : "";
  return {
    "access-control-allow-methods": "GET,POST,OPTIONS",
    "access-control-allow-headers": "content-type,x-api-key,authorization,idempotency-key",
    "vary": "Origin",
    ...(allowOrigin ? { "access-control-allow-origin": allowOrigin } : {}),
  };
}

async function audit(env, event, actor, detail) {
  await env.DB.prepare(
    "INSERT INTO audit_log(event,actor,detail,created_at) VALUES(?,?,?,datetime('now'))",
  ).bind(event, actor, detail).run();
}

function mapDecision(row) {
  if (!row) return null;
  return { ...row, by: row.actor, text: row.decision_text, at: row.created_at };
}

async function getOrder(env, id) {
  const order = await env.DB.prepare("SELECT * FROM orders WHERE id=?").bind(id).first();
  if (!order) return null;
  const [debates, stances, decisions] = await Promise.all([
    env.DB.prepare("SELECT id,order_id,author,kind,message_text,created_at FROM debates WHERE order_id=? ORDER BY created_at,id").bind(id).all(),
    env.DB.prepare("SELECT id,order_id,author,position,created_at FROM stances WHERE order_id=? ORDER BY created_at,id").bind(id).all(),
    env.DB.prepare("SELECT id,order_id,decision,actor,decision_text,created_at FROM decisions WHERE order_id=? ORDER BY created_at,id").bind(id).all(),
  ]);
  const latestDebate = (debates.results || []).at(-1) || null;
  // Preserve all rows, but only positions after the last debate count.
  const validStances = (stances.results || []).filter(row =>
    !latestDebate || row.created_at > latestDebate.created_at
  );
  const latestStances = {};
  for (const row of validStances) latestStances[row.author] = row.position;
  const gpt = latestStances.gpt;
  const bob = latestStances.bob || latestStances.muse;
  const consensus = gpt === "consenso" && bob === "consenso";
  const impasse = Boolean(gpt && bob && !consensus);
  const debate = (debates.results || []).map(r => ({ ...r, text: r.message_text, at: r.created_at }));
  const decisionRows = (decisions.results || []).map(mapDecision);
  return {
    ...order,
    order: order.order_text,
    createdAt: order.created_at,
    updatedAt: order.updated_at,
    debate,
    debates: debate,
    stances: latestStances,
    positions: latestStances,
    decisions: decisionRows,
    decision: decisionRows.at(-1) || null,
    consensus,
    impasse,
    // Do not leak a stale executable status when current-round consensus is invalid.
    status: ["cancelada", "arquivada_teste"].includes(order.status)
      ? order.status
      : consensus ? "executavel_aguardando_bob"
      : impasse ? "impasse_aguardando_washington" : "em_debate",
  };
}

async function listOrders(env) {
  const { results } = await env.DB.prepare("SELECT * FROM orders ORDER BY created_at DESC,id DESC").all();
  const orders = [];
  for (const row of results || []) {
    const detail = await getOrder(env, row.id);
    if (detail) orders.push(detail);
  }
  return orders;
}

function stableStringify(value) {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(stableStringify).join(",")}]`;
  return `{${Object.keys(value).sort().map(k => `${JSON.stringify(k)}:${stableStringify(value[k])}`).join(",")}}`;
}

async function bodyHash(body) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(stableStringify(body)));
  return [...new Uint8Array(digest)].map(x => x.toString(16).padStart(2, "0")).join("");
}

async function cachedIdempotent(env, key, requestHash) {
  if (!key) return null;
  const row = await env.DB.prepare("SELECT response FROM idempotency_keys WHERE key=?").bind(key).first();
  if (!row || typeof row.response !== "string") return null;
  try {
    const parsed = JSON.parse(row.response);
    if (parsed && parsed.__idem === 1) {
      if (requestHash && parsed.requestHash !== requestHash) {
        return json({ error: "idempotency_key_reused_with_different_body" }, 409);
      }
      return json(parsed.body, parsed.status);
    }
    // Legacy rows written by the previous Worker stored the raw body only.
    if (parsed && typeof parsed.status === "number" && "body" in parsed) return json(parsed.body, parsed.status);
    return json(parsed);
  } catch { return null; }
}

async function rememberIdempotent(env, key, body, status, requestHash) {
  if (!key) return;
  await env.DB.prepare("INSERT OR IGNORE INTO idempotency_keys(key,response,created_at) VALUES(?,?,datetime('now'))")
    .bind(key, JSON.stringify({ __idem: 1, status, body, requestHash })).run();
}

async function route(req, env, actor, url) {
  const path = url.pathname.replace(/^\/api/, "") || "/";
  if (req.method === "GET" && path === "/health") return json({ ok: true, service: "cerebro-hibrido-ponte", storage: "cloudflare-d1" });

  if (req.method === "GET" && path === "/orders") {
    return json({ orders: await listOrders(env), storage: "cloudflare-d1" });
  }
  if (req.method === "GET" && path === "/alerts") {
    const { results } = await env.DB.prepare("SELECT * FROM alerts WHERE status='open' ORDER BY created_at DESC").all();
    return json({ alerts: results || [] });
  }
  if (req.method === "POST" && path === "/orders") {
    if (actor !== "washington") return json({ error: "founder_only" }, 403);
    const body = await req.json().catch(() => ({}));
    const idemRaw = req.headers.get("idempotency-key");
    const hash = idemRaw ? await bodyHash(body) : null;
    const idem = idemRaw ? `${actor}:create:${idemRaw}`.slice(0, 240) : null;
    const cached = await cachedIdempotent(env, idem, hash);
    if (cached) return cached;
    const title = cleanText(body.title, 300);
    const orderText = cleanText(body.order || body.text);
    if (!title || !orderText) return json({ error: "invalid_order" }, 400);
    const id = `CH-${Date.now().toString(36).toUpperCase()}-${crypto.randomUUID().slice(0, 8).toUpperCase()}`;
    const now = new Date().toISOString();
    await env.DB.prepare("INSERT INTO orders(id,title,order_text,project,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?)")
      .bind(id, title, orderText, cleanText(body.project || "", 300) || "", "em_debate", now, now).run();
    await audit(env, "order_created", actor, id);
    const result = await getOrder(env, id);
    await rememberIdempotent(env, idem, result, 201, hash);
    return json(result, 201);
  }

  const match = path.match(/^\/orders\/([^/]+)(?:\/(debate|stance|decision))?$/);
  if (!match) return json({ error: "route_not_found" }, 404);
  const id = decodeURIComponent(match[1]);
  if (req.method === "GET" && !match[2]) {
    const order = await getOrder(env, id);
    return order ? json(order) : json({ error: "not_found" }, 404);
  }
  if (req.method !== "POST" || !match[2]) return json({ error: "method_not_allowed" }, 405);

  const body = await req.json().catch(() => ({}));
  const idemRaw = req.headers.get("idempotency-key");
  const hash = idemRaw ? await bodyHash(body) : null;
  const idem = idemRaw ? `${actor}:${match[2]}:${id}:${idemRaw}`.slice(0, 240) : null;
  const cached = await cachedIdempotent(env, idem, hash);
  if (cached) return cached;

  const exists = await env.DB.prepare("SELECT id FROM orders WHERE id=?").bind(id).first();
  if (!exists) return json({ error: "not_found" }, 404);

  if (match[2] === "debate") {
    const author = claimedAuthor(actor, body.author, "debate");
    const message = cleanText(body.text);
    if (!author || !message) return json({ error: "author_mismatch_or_invalid_text" }, 403);
    const debateId = crypto.randomUUID();
    const now = new Date().toISOString();
    const kind = cleanText(body.kind || "parecer", 80) || "parecer";
    await env.DB.prepare("INSERT INTO debates(id,order_id,author,kind,message_text,created_at) VALUES(?,?,?,?,?,?)")
      .bind(debateId, id, author, kind, message, now).run();
    // A new opinion logically invalidates prior consensus; history remains append-only.
    // Terminal orders (cancelada/arquivada_teste) keep their status: a late
    // debate must not resurrect them (adaptation of the consensus package,
    // registered in docs/STORAGE-D1-2026-12-28.md).
    await env.DB.prepare("UPDATE orders SET status=CASE WHEN status IN ('cancelada','arquivada_teste') THEN status ELSE 'em_debate' END,updated_at=? WHERE id=?").bind(now, id).run();
    await audit(env, "debate", actor, id);
    const result = await getOrder(env, id);
    await rememberIdempotent(env, idem, result, 200, hash);
    return json(result);
  }

  if (match[2] === "stance") {
    const author = claimedAuthor(actor, body.author, "stance");
    if (!author || !ALLOWED_STANCES.has(body.position)) return json({ error: "stance_invalid_or_actor_forbidden" }, 403);
    // Ensure the new stance sorts strictly after the latest debate, even in the same millisecond.
    const latestDebate = await env.DB.prepare(
      "SELECT created_at FROM debates WHERE order_id=? ORDER BY created_at DESC,id DESC LIMIT 1"
    ).bind(id).first();
    const debateTs = latestDebate ? Date.parse(latestDebate.created_at) : NaN;
    const debateMs = Number.isFinite(debateTs) ? debateTs : 0;
    const now = new Date(Math.max(Date.now(), debateMs + (Number.isFinite(debateTs) ? 1 : 0))).toISOString();
    await env.DB.prepare("INSERT INTO stances(id,order_id,author,position,created_at) VALUES(?,?,?,?,?)")
      .bind(crypto.randomUUID(), id, author, body.position, now).run();
    const gpt = await env.DB.prepare("SELECT position FROM stances WHERE order_id=? AND author='gpt' AND created_at>? ORDER BY created_at DESC,id DESC LIMIT 1").bind(id, latestDebate?.created_at || "").first();
    const bob = await env.DB.prepare("SELECT position FROM stances WHERE order_id=? AND author IN ('bob','muse') AND created_at>? ORDER BY created_at DESC,id DESC LIMIT 1").bind(id, latestDebate?.created_at || "").first();
    const consensus = gpt?.position === "consenso" && bob?.position === "consenso";
    const impasse = Boolean(gpt && bob && !consensus);
    const status = consensus ? "executavel_aguardando_bob" : impasse ? "impasse_aguardando_washington" : "em_debate";
    await env.DB.prepare("UPDATE orders SET status=?,updated_at=? WHERE id=?").bind(status, now, id).run();
    await audit(env, "stance", actor, `${id}:${author}:${body.position}`);
    const result = await getOrder(env, id);
    await rememberIdempotent(env, idem, result, 200, hash);
    return json(result);
  }

  if (match[2] === "decision") {
    if (actor !== "washington") return json({ error: "founder_only" }, 403);
    if (!ALLOWED_DECISIONS.has(body.decision)) return json({ error: "invalid_decision" }, 400);
    const now = new Date().toISOString();
    await env.DB.prepare("INSERT INTO decisions(id,order_id,decision,actor,decision_text,created_at) VALUES(?,?,?,?,?,?)")
      .bind(crypto.randomUUID(), id, body.decision, "washington", cleanText(body.text || "", MAX_TEXT) || "", now).run();
    const status = body.decision === "liberar" ? "executavel_aguardando_bob" : body.decision === "cancelar" ? "cancelada" : "em_debate";
    await env.DB.prepare("UPDATE orders SET status=?,updated_at=? WHERE id=?").bind(status, now, id).run();
    await audit(env, "decision", actor, `${id}:${body.decision}`);
    const result = await getOrder(env, id);
    await rememberIdempotent(env, idem, result, 200, hash);
    return json(result);
  }
  return json({ error: "route_not_found" }, 404);
}

export default {
  async fetch(req, env) {
    const headers = corsHeaders(req, env);
    if (req.method === "OPTIONS") {
      if (!headers["access-control-allow-origin"]) return new Response(null, { status: 403, headers });
      return new Response(null, { status: 204, headers });
    }
    const url = new URL(req.url);
    if (url.pathname === "/") {
      return new Response(`<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><title>Cérebro Híbrido — Ponte</title><body style="font-family:system-ui;margin:20px"><h1>Cérebro Híbrido — Ponte de comunicação</h1><p>API de comunicação com storage canônico em Cloudflare D1. Use a API autenticada.</p><p><a href="/health">health</a></p>`, { headers: { "content-type": "text/html;charset=utf-8", ...headers } });
    }
    if (url.pathname === "/health" || url.pathname === "/api/health") {
      return json({ ok: true, service: "cerebro-hibrido-ponte", storage: "cloudflare-d1" }, 200, headers);
    }
    const actor = resolveActor(req, env);
    if (!actor) return json({ error: "unauthorized" }, 401, headers);
    try {
      const response = await route(req, env, actor, url);
      const merged = new Headers(response.headers);
      for (const [k, v] of Object.entries(headers)) merged.set(k, v);
      return new Response(response.body, { status: response.status, headers: merged });
    } catch (error) {
      // Do not leak SQL, bindings, credentials, or internal exception details.
      return json({ error: "internal_storage_error" }, 500, headers);
    }
  },
};
