#!/usr/bin/env python3
"""Apply only the additive MVP compatibility migrations; requires explicit confirmation."""
from __future__ import annotations
import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = (
    ROOT / "infrastructure/database/postgres/003_mvp_compat.sql",
    ROOT / "infrastructure/database/postgres/004_identity_rls.sql",
)

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--confirm-apply", action="store_true")
    p.add_argument("--expected-database", required=True,
                   help="Nome exato do banco de teste esperado.")
    args = p.parse_args()
    if not args.confirm_apply or os.getenv("CEREBRO_ALLOW_SCHEMA_MIGRATION") != "YES":
        p.error("Exige --confirm-apply e CEREBRO_ALLOW_SCHEMA_MIGRATION=YES.")
    dsn = os.getenv("CEREBRO_MIGRATION_DATABASE_URL")
    if not dsn:
        p.error("Defina CEREBRO_MIGRATION_DATABASE_URL com credencial de migration owner.")
    try:
        import psycopg
    except ImportError:
        p.error("Instale psycopg 3: pip install 'psycopg[binary]>=3.2,<4'.")
    with psycopg.connect(dsn, autocommit=False) as conn:
        dbname = conn.execute("SELECT current_database()").fetchone()[0]
        if dbname != args.expected_database:
            p.error(f"Banco inesperado: {dbname!r}; esperado {args.expected_database!r}.")
        if not (dbname.startswith("cerebro_test") or dbname.startswith("cerebro_restore_test")):
            p.error("Por segurança, este instalador aceita somente banco de teste descartável.")
        conn.execute("CREATE SCHEMA IF NOT EXISTS cerebro_mvp")
        conn.execute("""CREATE TABLE IF NOT EXISTS cerebro_mvp.schema_migrations (
            version INTEGER PRIMARY KEY, name TEXT NOT NULL,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
        for path in MIGRATIONS:
            version = int(path.name[:3])
            exists = conn.execute(
                "SELECT 1 FROM cerebro_mvp.schema_migrations WHERE version=%s", (version,)
            ).fetchone()
            if exists:
                print(f"Já aplicada: {path.name}")
                continue
            sql = path.read_text(encoding="utf-8")
            conn.execute(sql, prepare=False)
            print(f"Aplicada: {path.name}")
        conn.commit()
    print("Migrações aplicadas somente no banco de teste indicado.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
