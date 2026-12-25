-- Cérebro Híbrido — migração 002: integridade e governança financeira
-- Preserva no PostgreSQL os controles financeiros do MVP SQLite.
SET search_path = cerebro_hibrido, public;

ALTER TABLE proposals
    ADD CONSTRAINT proposals_hash_sha256
    CHECK (content_hash ~ '^[0-9a-f]{64}$') NOT VALID;
ALTER TABLE proposal_versions
    ADD CONSTRAINT proposal_versions_hash_sha256
    CHECK (content_hash ~ '^[0-9a-f]{64}$') NOT VALID;
ALTER TABLE audit_events
    ADD CONSTRAINT audit_previous_hash_sha256
    CHECK (previous_hash ~ '^[0-9a-f]{64}$') NOT VALID,
    ADD CONSTRAINT audit_event_hash_sha256
    CHECK (event_hash ~ '^[0-9a-f]{64}$') NOT VALID;

ALTER TABLE tasks ADD COLUMN IF NOT EXISTS idempotency_key TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS idx_tasks_idempotency
    ON tasks(project_id, idempotency_key) WHERE idempotency_key IS NOT NULL;
ALTER TABLE executions ADD COLUMN IF NOT EXISTS idempotency_key TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS idx_executions_idempotency
    ON executions(task_id, idempotency_key) WHERE idempotency_key IS NOT NULL;

CREATE TABLE IF NOT EXISTS provider_authorizations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    provider TEXT NOT NULL,
    service TEXT NOT NULL,
    product TEXT NOT NULL,
    purpose TEXT NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('free','paid')),
    valid_from DATE NOT NULL,
    valid_until DATE,
    review_due DATE,
    conditions TEXT NOT NULL DEFAULT '',
    founder TEXT NOT NULL,
    approval_reference TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active','revoked','expired')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (mode <> 'paid' OR valid_until IS NOT NULL),
    CHECK (mode <> 'free' OR review_due IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS expense_authorizations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    provider_authorization_id BIGINT NOT NULL
        REFERENCES provider_authorizations(id),
    purpose TEXT NOT NULL,
    amount_limit_cents BIGINT NOT NULL CHECK (amount_limit_cents > 0),
    currency CHAR(3) NOT NULL,
    period TEXT NOT NULL CHECK (period IN ('monthly','annual','one_time')),
    valid_from DATE NOT NULL,
    valid_until DATE NOT NULL,
    founder TEXT NOT NULL,
    approval_reference TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active','revoked','expired')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS expense_ledger (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    expense_authorization_id BIGINT NOT NULL
        REFERENCES expense_authorizations(id),
    idempotency_key TEXT NOT NULL,
    reserved_cents BIGINT NOT NULL CHECK (reserved_cents > 0),
    actual_cents BIGINT CHECK (actual_cents >= 0),
    currency CHAR(3) NOT NULL,
    purpose TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('reserved','settled','released','expired')),
    actor TEXT NOT NULL,
    reason TEXT NOT NULL DEFAULT '',
    cycle_start DATE NOT NULL,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (expense_authorization_id, idempotency_key)
);

CREATE TABLE IF NOT EXISTS financial_blocks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reason TEXT NOT NULL,
    detail JSONB NOT NULL DEFAULT '{}'::jsonb,
    notified_to TEXT NOT NULL DEFAULT 'bob',
    notification_status TEXT NOT NULL DEFAULT 'pending_local'
        CHECK (notification_status IN ('pending_local','delivered','failed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_expense_ledger_auth_cycle
    ON expense_ledger(expense_authorization_id, cycle_start, status);
