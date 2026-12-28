#!/usr/bin/env python3
"""Apply 003-006 only to an explicitly named disposable test database."""
from __future__ import annotations
import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = tuple(
    ROOT / "infrastructure/database/postgres" / name
    for name in ("003_mvp_compat.sql", "004_identity_rls.sql", "005_security_hardening.sql", "006_founder_decision_immutability.sql")
)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirm-apply", action="store_true")
    parser.add_argument("--expected-database", required=True)
    args = parser.parse_args()
    if not args.confirm_apply or os.getenv("CEREBRO_ALLOW_SCHEMA_MIGRATION") != "YES":
        parser.error("Exige --confirm-apply e CEREBRO_ALLOW_SCHEMA_MIGRATION=YES.")
    dsn = os.getenv("CEREBRO_MIGRATION_DATABASE_URL")
    if not dsn:
        parser.error("Defina CEREBRO_MIGRATION_DATABASE_URL fora do Git.")
    if not (args.expected_database.startswith("cerebro_test") or
            args.expected_database.startswith("cerebro_restore_test")):
        parser.error("Aceita somente banco cerebro_test* ou cerebro_restore_test*.")
    try:
        import psycopg
    except ImportError:
        parser.error("Instale psycopg 3: pip install 'psycopg[binary]>=3.2,<4'.")
    with psycopg.connect(dsn, autocommit=False) as conn:
        dbname = conn.execute("SELECT current_database()").fetchone()[0]
        if dbname != args.expected_database:
            parser.error(f"Banco {dbname!r} difere do esperado {args.expected_database!r}.")
        conn.execute("CREATE SCHEMA IF NOT EXISTS cerebro_mvp")
        conn.execute("""CREATE TABLE IF NOT EXISTS cerebro_mvp.schema_migrations (
            version INTEGER PRIMARY KEY, name TEXT NOT NULL,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
        for path in MIGRATIONS:
            version = int(path.name[:3])
            if conn.execute(
                "SELECT 1 FROM cerebro_mvp.schema_migrations WHERE version=%s", (version,)
            ).fetchone():
                print(f"Já aplicada: {path.name}")
                continue
            conn.execute(path.read_text(encoding="utf-8"), prepare=False)
            print(f"Aplicada: {path.name}")
        conn.commit()
    print("Migrações concluídas no banco descartável indicado.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
