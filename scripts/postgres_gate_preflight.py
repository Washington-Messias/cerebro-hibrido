"""Preflight somente leitura; exige quatro DSNs de banco descartável."""
import os, sys
VARS=("CEREBRO_TEST_FOUNDER_DATABASE_URL","CEREBRO_TEST_GPT_DATABASE_URL",
"CEREBRO_TEST_MUSE_DATABASE_URL","CEREBRO_TEST_FINANCE_DATABASE_URL")
def main():
 try: import psycopg
 except ImportError: print("Instale psycopg[binary]>=3.2,<4"); return 2
 errors=[]
 for key in VARS:
  dsn=os.getenv(key)
  if not dsn: errors.append(key+" ausente"); continue
  try:
   with psycopg.connect(dsn,connect_timeout=5) as c:
    db,su,cu,superuser,bypass=c.execute("""SELECT current_database(),session_user,current_user,
      r.rolsuper,r.rolbypassrls FROM pg_roles r WHERE r.rolname=session_user""").fetchone()
    if not db.startswith("cerebro_test"): errors.append(key+": banco não descartável")
    if su!=cu: errors.append(key+": identidade divergente")
    if superuser or bypass: errors.append(key+": superuser/BYPASSRLS")
    print(f"{key}: conectado como {su} em {db}")
  except Exception as e: errors.append(key+": "+type(e).__name__+": "+str(e).splitlines()[0][:150])
 if errors:
  print("PREFLIGHT REPROVADO")
  for e in errors: print("- "+e)
  return 2
 print("PREFLIGHT BÁSICO APROVADO; não substitui testes comportamentais/RLS.")
 return 0
if __name__=="__main__": raise SystemExit(main())
