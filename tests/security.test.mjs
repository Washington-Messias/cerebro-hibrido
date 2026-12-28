import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveActor, canClaimAuthor, isAllowedDecision } from '../api/api-security.mjs';

const env = {
  CEREBRO_API_KEY_GPT: 'gpt-test-secret',
  CEREBRO_API_KEY_BOB: 'bob-test-secret',
  CEREBRO_API_KEY_FOUNDER: 'founder-test-secret',
};

test('resolveActor derives GPT, Bob and founder only from distinct credentials', () => {
  assert.equal(resolveActor({ 'x-api-key': env.CEREBRO_API_KEY_GPT }, env), 'gpt');
  assert.equal(resolveActor({ 'x-api-key': env.CEREBRO_API_KEY_BOB }, env), 'bob');
  assert.equal(resolveActor({ authorization: `Bearer ${env.CEREBRO_API_KEY_FOUNDER}` }, env), 'washington');
  assert.equal(resolveActor({ 'x-api-key': 'wrong' }, env), null);
  assert.equal(resolveActor({}, env), null);
});

test('credential reuse across roles fails closed', () => {
  const reused = { ...env, CEREBRO_API_KEY_FOUNDER: env.CEREBRO_API_KEY_BOB };
  assert.equal(resolveActor({ 'x-api-key': env.CEREBRO_API_KEY_BOB }, reused), null);
});

test('GPT cannot claim Bob, Muse or Washington identity', () => {
  for (const author of ['bob', 'muse', 'washington']) assert.equal(canClaimAuthor('gpt', author, 'debate'), false);
  assert.equal(canClaimAuthor('gpt', 'gpt', 'debate'), true);
});

test('Bob/Muse credential cannot claim Washington identity', () => {
  assert.equal(canClaimAuthor('bob', 'washington', 'debate'), false);
  assert.equal(canClaimAuthor('bob', 'washington', 'stance'), false);
  assert.equal(canClaimAuthor('bob', 'bob', 'debate'), true);
  assert.equal(canClaimAuthor('bob', 'muse', 'debate'), true);
  assert.equal(canClaimAuthor('bob', 'muse', 'stance'), true);
});

test('founder does not debate: Washington identity is not a debate author (aligned with the Ponte)', () => {
  assert.equal(canClaimAuthor('washington', 'washington', 'debate'), false);
  assert.equal(canClaimAuthor('gpt', 'washington', 'debate'), false);
  assert.equal(canClaimAuthor('bob', 'washington', 'debate'), false);
});

test('founder cannot be represented as a stance author', () => {
  assert.equal(canClaimAuthor('washington', 'washington', 'stance'), false);
});

test('decision vocabulary is allow-listed', () => {
  for (const value of ['liberar', 'cancelar', 'debate']) assert.equal(isAllowedDecision(value), true);
  for (const value of ['', 'approve', 'approved', 'delete', null]) assert.equal(isAllowedDecision(value), false);
});
