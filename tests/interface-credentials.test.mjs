import test from "node:test";
import assert from "node:assert/strict";
import { credentialForAction, headersForAction, ACTION_CREDENTIAL } from "../interface-ordens/credential-routing.mjs";

const secrets = { founderKey: "founder-secret", bobKey: "bob-secret" };

test("ações do fundador usam a credencial do fundador", () => {
  assert.equal(credentialForAction("createorder", secrets), "founder-secret");
  assert.equal(credentialForAction("founderdecision", secrets), "founder-secret");
});

test("debate, stance, entrega, veredito e leituras usam a credencial do Bob", () => {
  for (const action of ["adddebateentry", "registerstance", "registerdelivery", "gptverdict", "concludeorder", "getboard", "listorders", "getorderstate"]) {
    assert.equal(credentialForAction(action, secrets), "bob-secret", action);
  }
});

test("blocos são locais e não usam credencial da API", () => {
  assert.equal(credentialForAction("createblock", secrets), null);
  assert.deepEqual(headersForAction("updateblock", secrets), {});
});

test("ação desconhecida e credenciais iguais são recusadas", () => {
  assert.throws(() => credentialForAction("dropdatabase", secrets), /sem rota/);
  assert.throws(() => credentialForAction("createorder", { founderKey: "same", bobKey: "same" }), /distintas/);
  assert.equal(ACTION_CREDENTIAL.setapikey, undefined);
});
