import { timingSafeEqual } from 'node:crypto';

function equalSecret(candidate, expected) {
  if (typeof candidate !== 'string' || typeof expected !== 'string' || !candidate || !expected) return false;
  const a = Buffer.from(candidate, 'utf8');
  const b = Buffer.from(expected, 'utf8');
  return a.length === b.length && timingSafeEqual(a, b);
}

/** Resolve exactly one actor from server-side credentials; ambiguous key reuse fails closed. */
export function resolveActor(headers, env) {
  const apiKey = headers?.['x-api-key'] ?? headers?.['X-Api-Key'] ?? '';
  const authorization = headers?.authorization ?? headers?.Authorization ?? '';
  const bearer = typeof authorization === 'string'
    ? (authorization.match(/^Bearer\s+(.+)$/i)?.[1] ?? '')
    : '';
  const candidate = typeof apiKey === 'string' && apiKey ? apiKey : bearer;
  if (!candidate) return null;

  const matches = [];
  if (equalSecret(candidate, env.CEREBRO_API_KEY_GPT)) matches.push('gpt');
  if (equalSecret(candidate, env.CEREBRO_API_KEY_BOB)) matches.push('bob');
  if (equalSecret(candidate, env.CEREBRO_API_KEY_FOUNDER)) matches.push('washington');
  return matches.length === 1 ? matches[0] : null;
}

/** Validate the claimed author against the authenticated actor and endpoint semantics. */
export function canClaimAuthor(actor, author, action) {
  if (action === 'debate') {
    if (actor === 'gpt') return author === 'gpt';
    if (actor === 'bob') return author === 'bob' || author === 'muse';
    // Aligned with the canonical Ponte/D1 Worker: the founder does not
    // debate or take stances; Washington acts by creating orders and by
    // decision. Previously this branch let the founder credential register
    // debate as 'washington', diverging from the Ponte (consensus fix,
    // docs/STORAGE-D1-2026-12-28.md).
    return false;
  }
  if (action === 'stance') {
    if (actor === 'gpt') return author === 'gpt';
    if (actor === 'bob') return author === 'bob' || author === 'muse';
    return false;
  }
  return false;
}

export function isAllowedDecision(decision) {
  return ['liberar', 'cancelar', 'debate'].includes(decision);
}
