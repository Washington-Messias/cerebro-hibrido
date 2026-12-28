import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveActor } from '../cloudflare-ponte/src/index.js';
import { createCredentialSession } from '../ui/credentials.js';

const env = { GPT_KEY: 'gpt-secret', BOB_KEY: 'bob-secret', FOUNDER_KEY: 'founder-secret' };
const req = (key) => new Request('https://example.test/api/orders', { headers: { 'x-api-key': key } });

test('identity comes from distinct server credentials', () => {
  assert.equal(resolveActor(req(env.GPT_KEY), env), 'gpt');
  assert.equal(resolveActor(req(env.BOB_KEY), env), 'bob');
  assert.equal(resolveActor(req(env.FOUNDER_KEY), env), 'washington');
  assert.equal(resolveActor(req('wrong'), env), null);
});

test('reused credentials fail closed', () => {
  const reused = { ...env, FOUNDER_KEY: env.BOB_KEY };
  assert.equal(resolveActor(req(env.BOB_KEY), reused), null);
});

test('UI routes founder-only and agent actions to different keys', () => {
  const session = createCredentialSession({ founderKey: env.FOUNDER_KEY, bobKey: env.BOB_KEY });
  assert.equal(session.headers('create-order')['x-api-key'], env.FOUNDER_KEY);
  assert.equal(session.headers('decision')['x-api-key'], env.FOUNDER_KEY);
  assert.equal(session.headers('debate')['x-api-key'], env.BOB_KEY);
  assert.equal(session.headers('stance')['x-api-key'], env.BOB_KEY);
  assert.equal(session.headers('read')['x-api-key'], env.BOB_KEY);
  assert.throws(() => session.headers('arbitrary-role'), /Operação sem rota/);
});

test('UI rejects same credential for founder and Bob', () => {
  assert.throws(() => createCredentialSession({ founderKey: 'same', bobKey: 'same' }), /distintas/);
});
