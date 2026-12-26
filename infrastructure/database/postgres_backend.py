"""PostgreSQL compatibility backend for the Cérebro Híbrido MVP.

Requires psycopg 3. The runtime role must be mapped in cerebro_mvp.app_principals.
The caller identity is derived from PostgreSQL session_user, never from --agent.
"""
from __future__ import annotations

import os
import re
from typing import Any


class PostgresDatabaseError(RuntimeError):
    """Safe-to-display PostgreSQL backend error."""


class HybridRow(dict):
    """Mapping row that also supports SQLite-style integer indexing."""

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, int):
            try:
                return list(self.values())[key]
            except IndexError:
                raise IndexError(key) from None
        return super().__getitem__(key)


class CursorAdapter:
    def __init__(self, cursor):
        self._cursor = cursor
        self.lastrowid = None

    @property
    def rowcount(self):
        return self._cursor.rowcount

    def execute(self, sql: str, params=()):
        sql, wants_id = translate_sql(sql)
        try:
            self._cursor.execute(sql, tuple(params or ()))
            if wants_id:
                row = self._cursor.fetchone()
                self.lastrowid = row["id"] if row else None
                self._buffered = row
            else:
                self._buffered = None
        except Exception as exc:
            raise PostgresDatabaseError(_safe_error(exc)) from exc
        return self

    def fetchone(self):
        buffered = getattr(self, "_buffered", None)
        if buffered is not None:
            self._buffered = None
            return HybridRow(buffered)
        row = self._cursor.fetchone()
        return HybridRow(row) if row is not None else None

    def fetchall(self):
        buffered = getattr(self, "_buffered", None)
        self._buffered = None
        rows = ([buffered] if buffered is not None else []) + self._cursor.fetchall()
        return [HybridRow(row) for row in rows]

    def __iter__(self):
        return iter(self.fetchall())


class ConnectionAdapter:
    def __init__(self, conn):
        self._conn = conn

    def execute(self, sql: str, params=()):
        cur = self._conn.cursor()
        return CursorAdapter(cur).execute(sql, params)

    def executemany(self, sql: str, seq):
        sql, _ = translate_sql(sql)
        try:
            cur = self._conn.cursor()
            cur.executemany(sql, seq)
            return CursorAdapter(cur)
        except Exception as exc:
            raise PostgresDatabaseError(_safe_error(exc)) from exc

    def commit(self):
        try:
            self._conn.commit()
        except Exception as exc:
            raise PostgresDatabaseError(_safe_error(exc)) from exc

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False


def _safe_error(exc: Exception) -> str:
    # Driver messages may contain SQL or connection details. Do not echo DSNs.
    msg = str(exc).splitlines()[0][:240]
    msg = re.sub(r"(postgres(?:ql)?://)[^ ]+", r"\1[redacted]", msg, flags=re.I)
    msg = re.sub(r"password\s*=\s*[^ ]+", "password=[redacted]", msg, flags=re.I)
    return f"Falha PostgreSQL: {msg}"


def translate_sql(sql: str) -> tuple[str, bool]:
    """Translate the small SQLite SQL subset used by governance.py."""
    translated = sql.strip()
    translated = re.sub(
        r"strftime\('%Y-%m-%dT%H:%M:%fZ','now'\)",
        """to_char(clock_timestamp() AT TIME ZONE 'UTC',
                  'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')""",
        translated,
        flags=re.I,
    )
    # Project SQL uses qmark placeholders and does not put '?' in string literals.
    translated = translated.replace("?", "%s")

    wants_id = False
    match = re.match(
        r"^(INSERT\s+INTO\s+)([a-z_][a-z0-9_]*)\b",
        translated,
        flags=re.I,
    )
    id_tables = {
        "proposals", "reviews", "consensus_records", "provider_authorizations",
        "expense_authorizations", "expense_ledger", "financial_blocks",
    }
    if match and match.group(2).lower() in id_tables and not re.search(
        r"\bRETURNING\b", translated, flags=re.I
    ):
        translated += " RETURNING id"
        wants_id = True
    return translated, wants_id


def _load_psycopg():
    try:
        import psycopg
        from psycopg.rows import dict_row
        return psycopg, dict_row
    except ImportError as exc:
        raise PostgresDatabaseError(
            "Backend PostgreSQL requer psycopg 3. Instale: "
            "python -m pip install 'psycopg[binary]>=3.2,<4'."
        ) from exc


def connect_postgres(*, create: bool = True) -> ConnectionAdapter:
    if not create and not os.getenv("CEREBRO_DATABASE_URL"):
        raise FileNotFoundError("CEREBRO_DATABASE_URL não configurada.")
    dsn = os.getenv("CEREBRO_DATABASE_URL")
    if not dsn:
        raise PostgresDatabaseError("CEREBRO_DATABASE_URL não configurada.")
    psycopg, dict_row = _load_psycopg()
    try:
        raw = psycopg.connect(dsn, row_factory=dict_row, connect_timeout=8)
        raw.execute("SET search_path TO cerebro_mvp, public")
        raw.execute("SET row_security = on")
        # session_user is the authenticated PostgreSQL login role.
        principal = raw.execute(
            """SELECT principal_id, principal_role
               FROM cerebro_mvp.app_principals
               WHERE db_role = session_user AND active = TRUE"""
        ).fetchone()
        if not principal:
            raw.rollback()
            raw.close()
            raise PostgresDatabaseError(
                "Principal PostgreSQL não cadastrado ou inativo; acesso negado."
            )
        raw.commit()
        return ConnectionAdapter(raw)
    except PostgresDatabaseError:
        raise
    except Exception as exc:
        raise PostgresDatabaseError(_safe_error(exc)) from exc


def transaction_postgres() -> ConnectionAdapter:
    conn = connect_postgres(create=False)
    try:
        conn.execute("BEGIN")
        # SQLite BEGIN IMMEDIATE serialized all writers. A single guard row
        # preserves deterministic append-only hash ordering and financial caps.
        conn.execute(
            "SELECT id FROM transaction_guard WHERE id = 1 FOR UPDATE"
        ).fetchone()
        return conn
    except Exception:
        conn.rollback()
        conn.close()
        raise


def initialize_postgres() -> None:
    """Validate readiness only. Schema changes are applied by explicit migration script."""
    conn = connect_postgres(create=False)
    try:
        row = conn.execute(
            "SELECT version FROM schema_migrations ORDER BY version DESC LIMIT 1"
        ).fetchone()
        if not row or row["version"] < 4:
            raise PostgresDatabaseError(
                "Schema cerebro_mvp incompleto. Execute scripts/postgres_migrate.py "
                "em banco isolado e obtenha revisão antes de habilitar o runtime."
            )
    finally:
        conn.close()


def backend_info() -> dict:
    backend = os.getenv("CEREBRO_BACKEND", "sqlite").strip().lower()
    if backend == "postgres":
        return {"backend": "postgres", "database": "PostgreSQL (DSN ocultada)",
                "schema": "cerebro_mvp", "default": False}
    if backend != "sqlite":
        raise PostgresDatabaseError("CEREBRO_BACKEND deve ser sqlite ou postgres.")
    return {"backend": "sqlite", "database": os.getenv(
        "CEREBRO_DB", "data/cerebro_hibrido.sqlite3"
    ), "default": True}
