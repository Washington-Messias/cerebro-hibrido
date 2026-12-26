from __future__ import annotations

import os
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS proposals (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 title TEXT NOT NULL, objective TEXT NOT NULL, benefit TEXT NOT NULL,
 risk TEXT NOT NULL, cost_estimate TEXT NOT NULL, scope TEXT NOT NULL,
 success_criteria TEXT NOT NULL, project_id TEXT NOT NULL,
 version INTEGER NOT NULL DEFAULT 1, content_hash TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN
 ('draft','under_review','awaiting_founder','approved','rejected','in_progress','completed','failed')),
 created_by TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
 decision_by TEXT, decision_at TEXT, decision_notes TEXT, result_summary TEXT
);
CREATE TABLE IF NOT EXISTS proposal_versions (
 proposal_id INTEGER NOT NULL REFERENCES proposals(id),
 version INTEGER NOT NULL, content_json TEXT NOT NULL, content_hash TEXT NOT NULL,
 created_by TEXT NOT NULL, created_at TEXT NOT NULL,
 PRIMARY KEY(proposal_id,version)
);
CREATE TABLE IF NOT EXISTS reviews (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 proposal_id INTEGER NOT NULL REFERENCES proposals(id),
 proposal_version INTEGER NOT NULL, proposal_hash TEXT NOT NULL,
 round INTEGER NOT NULL, agent TEXT NOT NULL CHECK(agent IN ('muse','gpt')),
 verdict TEXT NOT NULL CHECK(verdict IN ('recommend','approve_with_conditions','reject','needs_changes')),
 notes TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS consensus_records (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 proposal_id INTEGER NOT NULL REFERENCES proposals(id),
 proposal_version INTEGER NOT NULL, proposal_hash TEXT NOT NULL,
 agent TEXT NOT NULL CHECK(agent IN ('muse','gpt')),
 position TEXT NOT NULL CHECK(position IN ('consensus','no_consensus')),
 notes TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS provider_authorizations (
 id INTEGER PRIMARY KEY AUTOINCREMENT, provider TEXT NOT NULL, service TEXT NOT NULL,
 product TEXT NOT NULL, purpose TEXT NOT NULL, mode TEXT NOT NULL CHECK(mode IN ('free','paid')),
 valid_from TEXT NOT NULL, valid_until TEXT, review_due TEXT,
 conditions TEXT NOT NULL DEFAULT '', founder TEXT NOT NULL,
 approval_reference TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active'
 CHECK(status IN ('active','revoked','expired')), created_at TEXT NOT NULL,
 revoked_by TEXT, revoked_at TEXT, revoke_reason TEXT
);
CREATE TABLE IF NOT EXISTS expense_authorizations (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 provider_authorization_id INTEGER NOT NULL REFERENCES provider_authorizations(id),
 purpose TEXT NOT NULL, amount_limit_cents INTEGER NOT NULL CHECK(amount_limit_cents>0),
 currency TEXT NOT NULL, billing_period TEXT NOT NULL,
 valid_from TEXT NOT NULL, valid_until TEXT NOT NULL,
 requester TEXT NOT NULL, expected_benefit TEXT NOT NULL,
 payment_method_reference TEXT NOT NULL, approval_reference TEXT NOT NULL,
 founder TEXT NOT NULL, auto_renew INTEGER NOT NULL DEFAULT 0 CHECK(auto_renew=0),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','revoked','expired')),
 created_at TEXT NOT NULL, revoked_by TEXT, revoked_at TEXT, revoke_reason TEXT
);
CREATE TABLE IF NOT EXISTS expense_ledger (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 authorization_id INTEGER NOT NULL REFERENCES expense_authorizations(id),
 idempotency_key TEXT NOT NULL UNIQUE,
 amount_cents INTEGER NOT NULL CHECK(amount_cents>0),
 actual_amount_cents INTEGER CHECK(actual_amount_cents IS NULL OR actual_amount_cents>=0),
 period_key TEXT NOT NULL, currency TEXT NOT NULL, purpose TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('reserved','consumed','released')),
 expires_at TEXT, settled_by TEXT, settle_reason TEXT,
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS financial_blocks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 authorization_id INTEGER, reason TEXT NOT NULL, actor TEXT NOT NULL,
 notified_to TEXT NOT NULL DEFAULT 'bob',
 notification_status TEXT NOT NULL DEFAULT 'pending_local'
 CHECK(notification_status IN ('pending_local','delivered','acknowledged')),
 details TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_events (
 id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL, actor TEXT NOT NULL,
 entity_type TEXT NOT NULL, entity_id TEXT NOT NULL, payload_json TEXT NOT NULL,
 previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reviews_proposal ON reviews(proposal_id, agent, id);
CREATE INDEX IF NOT EXISTS idx_consensus_proposal ON consensus_records(proposal_id, agent, id);
CREATE INDEX IF NOT EXISTS idx_ledger_auth_period ON expense_ledger(authorization_id, period_key, state);
"""

_ADDED_COLUMNS = {
    "provider_authorizations": {
        "review_due": "TEXT",
        "conditions": "TEXT NOT NULL DEFAULT ''",
        "revoked_by": "TEXT",
        "revoked_at": "TEXT",
        "revoke_reason": "TEXT",
    },
    "expense_authorizations": {
        "revoked_by": "TEXT",
        "revoked_at": "TEXT",
        "revoke_reason": "TEXT",
    },
    "financial_blocks": {
        "notification_status": "TEXT NOT NULL DEFAULT 'pending_local'",
    },
    "expense_ledger": {
        "actual_amount_cents": "INTEGER",
        "expires_at": "TEXT",
        "settled_by": "TEXT",
        "settle_reason": "TEXT",
    },
}


def db_path() -> Path:
    return Path(os.environ.get("CEREBRO_DB", "data/cerebro_hibrido.sqlite3")).expanduser().resolve()


def _target(path=None) -> Path:
    return Path(path).expanduser().resolve() if path else db_path()


def connect(path=None, *, create: bool = True) -> sqlite3.Connection:
    if path is None and os.environ.get("CEREBRO_BACKEND", "sqlite").lower() == "postgres":
        from infrastructure.database.postgres_backend import connect_postgres
        return connect_postgres(create=create)
    target = _target(path)
    if not create and not target.exists():
        raise FileNotFoundError(
            f"Banco não encontrado em {target}. Rode 'python -m core.orchestrator init' primeiro."
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=20, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=20000")
    return conn


def _columns(conn, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


SCHEMA_VERSION = 2


def _backup_before_migration(target: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = target.with_name(f"{target.name}.backup-{stamp}")
    suffix = 1
    while backup.exists():
        backup = target.with_name(f"{target.name}.backup-{stamp}-{suffix}")
        suffix += 1
    shutil.copy2(target, backup)
    return backup


def initialize(path=None) -> Path:
    if path is None and os.environ.get("CEREBRO_BACKEND", "sqlite").lower() == "postgres":
        from infrastructure.database.postgres_backend import initialize_postgres
        initialize_postgres()
        return None
    target = _target(path)
    existed = target.exists() and target.stat().st_size > 0
    with connect(target) as conn:
        existing = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        if "proposals" in existing and "content_hash" not in _columns(conn, "proposals"):
            raise RuntimeError(
                "Banco de formato antigo detectado. Faça backup e migre com plano próprio; "
                "o inicializador não altera esse banco."
            )
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError(
                f"Banco em versão {version}, mais nova que a suportada ({SCHEMA_VERSION}); "
                "não alterado."
            )
        needs_migration = existed and bool(existing) and version < SCHEMA_VERSION
        if needs_migration:
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            _backup_before_migration(target)
        conn.executescript(SCHEMA)
        for table, columns in _ADDED_COLUMNS.items():
            present = _columns(conn, table)
            for name, definition in columns.items():
                if name not in present:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")
        conn.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
    return target


def transaction(path=None) -> sqlite3.Connection:
    if path is None and os.environ.get("CEREBRO_BACKEND", "sqlite").lower() == "postgres":
        from infrastructure.database.postgres_backend import transaction_postgres
        return transaction_postgres()
    conn = connect(path, create=False)
    conn.execute("BEGIN IMMEDIATE")
    return conn


def database_info() -> dict:
    from infrastructure.database.postgres_backend import backend_info
    return backend_info()
