-- Cérebro Híbrido — banco central PostgreSQL
-- Governança relacional + pareceres/respostas em JSONB.
-- Dados operacionais continuam nos bancos separados de cada projeto;
-- aqui ficam governança, pareceres, decisões, auditoria e ponteiros.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS cerebro_hibrido;
SET search_path = cerebro_hibrido, public;

CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'paused', 'archived')),
    repository_url TEXT,
    database_pointer JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS proposals (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id),
    title TEXT NOT NULL,
    objective TEXT NOT NULL,
    benefit TEXT NOT NULL,
    risk TEXT NOT NULL,
    cost_estimate TEXT NOT NULL,
    scope TEXT NOT NULL,
    success_criteria TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1 CHECK (version > 0),
    content_hash TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft','under_review','awaiting_founder','approved',
                          'rejected','in_progress','completed','failed')),
    created_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS proposal_versions (
    proposal_id BIGINT NOT NULL REFERENCES proposals(id),
    version INTEGER NOT NULL CHECK (version > 0),
    content_hash TEXT NOT NULL,
    body JSONB NOT NULL,
    created_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (proposal_id, version)
);

-- Pareceres, respostas e opiniões: campos de controle relacionais,
-- conteúdo livre e estruturado em body/payload JSONB. Append-only.
CREATE TABLE IF NOT EXISTS reviews (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    proposal_id BIGINT NOT NULL REFERENCES proposals(id),
    proposal_version INTEGER NOT NULL,
    proposal_hash TEXT NOT NULL,
    agent TEXT NOT NULL CHECK (agent IN ('gpt','muse')),
    verdict TEXT NOT NULL
        CHECK (verdict IN ('recommend','approve_with_conditions','reject','needs_changes')),
    body TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    source TEXT NOT NULL DEFAULT 'manual',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (proposal_id, proposal_version)
        REFERENCES proposal_versions(proposal_id, version)
);

CREATE TABLE IF NOT EXISTS consensus_records (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    proposal_id BIGINT NOT NULL REFERENCES proposals(id),
    proposal_version INTEGER NOT NULL,
    proposal_hash TEXT NOT NULL,
    agent TEXT NOT NULL CHECK (agent IN ('gpt','muse')),
    position TEXT NOT NULL CHECK (position IN ('consensus','no_consensus')),
    notes TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (proposal_id, proposal_version)
        REFERENCES proposal_versions(proposal_id, version)
);

CREATE TABLE IF NOT EXISTS decisions (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    proposal_id BIGINT NOT NULL REFERENCES proposals(id),
    proposal_version INTEGER NOT NULL,
    proposal_hash TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('approve','reject')),
    decided_by TEXT NOT NULL,
    notes TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (proposal_id, proposal_version)
        REFERENCES proposal_versions(proposal_id, version)
);

CREATE TABLE IF NOT EXISTS tasks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id),
    proposal_id BIGINT REFERENCES proposals(id),
    title TEXT NOT NULL,
    scope TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued'
        CHECK (status IN ('queued','assigned','in_progress','in_review',
                          'completed','failed','blocked','cancelled')),
    assigned_to TEXT,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS executions (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    task_id BIGINT NOT NULL REFERENCES tasks(id),
    executor TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('started','completed','failed')),
    evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
    cost_amount NUMERIC(14,2),
    cost_currency CHAR(3),
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS errors_and_measures (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id),
    task_id BIGINT REFERENCES tasks(id),
    error TEXT NOT NULL,
    measure TEXT NOT NULL,
    evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
    recorded_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS learning_candidates (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    project_id TEXT REFERENCES projects(id),
    source TEXT NOT NULL,
    content TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (status IN ('candidate','approved','rejected','superseded')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit_events (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_type TEXT NOT NULL,
    actor TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    previous_hash TEXT NOT NULL,
    event_hash TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS access_log (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    agent TEXT NOT NULL,
    project_id TEXT REFERENCES projects(id),
    purpose TEXT NOT NULL,
    scope TEXT NOT NULL,
    allowed BOOLEAN NOT NULL,
    detail JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_reviews_proposal
    ON reviews(proposal_id, agent, id DESC);
CREATE INDEX IF NOT EXISTS idx_reviews_payload
    ON reviews USING GIN(payload);
CREATE INDEX IF NOT EXISTS idx_consensus_proposal
    ON consensus_records(proposal_id, agent, id DESC);
CREATE INDEX IF NOT EXISTS idx_tasks_project_status
    ON tasks(project_id, status, id DESC);
CREATE INDEX IF NOT EXISTS idx_audit_entity
    ON audit_events(entity_type, entity_id, id);
CREATE INDEX IF NOT EXISTS idx_errors_project
    ON errors_and_measures(project_id, id DESC);

-- Append-only nas tabelas de governança e auditoria.
CREATE OR REPLACE FUNCTION cerebro_hibrido.block_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Registro append-only: % em % não é permitido', TG_OP, TG_TABLE_NAME;
END;
$$;

DO $$
DECLARE t TEXT;
BEGIN
    FOREACH t IN ARRAY ARRAY['proposal_versions','reviews','consensus_records',
                             'decisions','errors_and_measures','audit_events','access_log']
    LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS %I ON cerebro_hibrido.%I',
                       'append_only_' || t, t);
        EXECUTE format(
            'CREATE TRIGGER %I BEFORE UPDATE OR DELETE ON cerebro_hibrido.%I '
            'FOR EACH ROW EXECUTE FUNCTION cerebro_hibrido.block_mutation()',
            'append_only_' || t, t);
    END LOOP;
END;
$$;
