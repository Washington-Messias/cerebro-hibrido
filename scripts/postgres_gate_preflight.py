"""Preflight de quatro identidades independentes em DB descartável."""
import os
import sys

VARS = {
    "founder": "CEREBRO_TEST_FOUNDER_DATABASE_URL",
    "gpt": "CEREBRO_TEST_GPT_DATABASE_URL",
    "muse": "CEREBRO_TEST_MUSE_DATABASE_URL",
    "finance": "CEREBRO_TEST_FINANCE_DATABASE_URL",
}
EXPECTED = {
    "founder": ("cerebro_founder", "Washington", "founder"),
    "gpt": ("cerebro_gpt", "gpt", "gpt"),
    "muse": ("cerebro_muse", "muse", "muse"),
    "finance": ("cerebro_finance", "finance", "finance"),
}

def main():
    try:
        import psycopg
    except ImportError:
        print("Instale psycopg[binary]>=3.2,<4")
        return 2
    errors = []
    seen_db = set()
    for label, env_name in VARS.items():
        dsn = os.getenv(env_name)
        if not dsn:
            errors.append(f"{env_name}: ausente")
            continue
        try:
            with psycopg.connect(dsn, connect_timeout=5) as conn:
                row = conn.execute("""
                    SELECT current_database(), session_user, current_user,
                           r.rolsuper, r.rolbypassrls,
                           cerebro_mvp.app_principal_id(), cerebro_mvp.app_principal_role(), TRUE
                    FROM pg_roles r
                    WHERE r.rolname=session_user
                """).fetchone()
                db, session_user, current_user, superuser, bypass, principal, role, active = row
                exp_user, exp_principal, exp_role = EXPECTED[label]
                if not db.startswith("cerebro_test_"):
                    errors.append(f"{label}: banco {db!r} não é cerebro_test_*")
                seen_db.add(db)
                if session_user != exp_user or current_user != exp_user:
                    errors.append(f"{label}: identidade inesperada session_user={session_user}, current_user={current_user}")
                if superuser or bypass:
                    errors.append(f"{label}: role superuser/BYPASSRLS")
                if (principal, role, active) != (exp_principal, exp_role, True):
                    errors.append(f"{label}: principal cadastrado incorretamente: {(principal, role, active)!r}")
                print(f"{label}: db={db} role={session_user} principal={principal} ({role})")
        except Exception as exc:
            errors.append(f"{label}: {type(exc).__name__}: {str(exc).splitlines()[0][:180]}")
    if len(seen_db) != 1:
        errors.append("As quatro identidades devem apontar para o mesmo DB de teste isolado.")
    if errors:
        print("PREFLIGHT REPROVADO")
        for error in errors:
            print("- " + error)
        return 2
    print("PREFLIGHT DE IDENTIDADE APROVADO; ainda exige testes comportamentais.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
