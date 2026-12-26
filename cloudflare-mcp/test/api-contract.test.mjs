import test from "node:test";import assert from "node:assert/strict";import fs from "node:fs/promises";
const src=await fs.readFile(new URL("../src/index.js",import.meta.url),"utf8");
test("author gpt fixo, sem decision",()=>{assert.match(src,/author:"gpt"/);assert.doesNotMatch(src,/\/decision/);});
test("OAuth e escopos",()=>{assert.match(src,/OAuthProvider/);assert.match(src,/cerebro:read/);assert.match(src,/cerebro:write/);assert.match(src,/FOUNDER_PASSWORD/);});
test("sem segredo no código",()=>{assert.doesNotMatch(src,/MCP_KEY\s*=\s*"/);});
