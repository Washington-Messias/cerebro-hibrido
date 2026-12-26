#!/usr/bin/env python3
"""Read-only inventory of RLS, policies, grants and privileged functions."""
import os
import sys

def main():
    dsn = os.getenv("CEREBRO_MIGRATION_DATABASE_URL")
    if not dsn:
        print("Defina CEREBRO_MIGRATION_DATABASE_URL para o DB descartável.", file=sys.stderr)
        return 2
    try:
        import psycopg
    except ImportError:
        print("Instale psycopg[binary]>=3.2,<4", file=sys.stderr)
        return 2
    with psycopg.connect(dsn, connect_timeout=5) as conn:
        db = conn.execute("SELECT current_database()").fetchone()[0]
        if not db.startswith(("cerebro_test_", "cerebro_restore_test_")):
            print(f"Recusado: {db!r} não é banco descartável.", file=sys.stderr)
            return 2
        print(f"DATABASE: {db}")
        print("\n[TABLE RLS]")
        for row in conn.execute("""
            SELECT n.nspname, c.relname, c.relrowsecurity, c.relforcerowsecurity,
                   pg_get_userbyid(c.relowner)
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE n.nspname='cerebro_mvp' AND c.relkind='r'
            ORDER BY c.relname
        """):
            print("|".join(map(str, row)))
        print("\n[POLICIES]")
        for row in conn.execute("""
            SELECT tablename, policyname, roles, cmd, qual, with_check
            FROM pg_policies WHERE schemaname='cerebro_mvp'
            ORDER BY tablename, policyname
        """):
            print(repr(row))
        print("\n[ACL]")
        for row in conn.execute("""
            SELECT table_name, grantee, privilege_type
            FROM information_schema.role_table_grants
            WHERE table_schema='cerebro_mvp'
            ORDER BY table_name, grantee, privilege_type
        """):
            print("|".join(map(str, row)))
        print("\n[ROLES]")
        for row in conn.execute("""
            SELECT rolname, rolsuper, rolcreatedb, rolcreaterole, rolbypassrls
            FROM pg_roles WHERE rolname LIKE 'cerebro_%' ORDER BY rolname
        """):
            print("|".join(map(str, row)))
        print("\n[SECURITY DEFINER]")
        for row in conn.execute("""
            SELECT n.nspname, p.proname, pg_get_userbyid(p.proowner),
                   p.proconfig, pg_get_function_identity_arguments(p.oid)
            FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
            WHERE n.nspname='cerebro_mvp' AND p.prosecdef
            ORDER BY p.proname
        """):
            print(repr(row))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
