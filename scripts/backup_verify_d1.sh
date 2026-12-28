#!/usr/bin/env bash
# Backup verificável do D1 da Ponte (Cérebro Híbrido).
#
# Requer sessão Wrangler autenticada do Washington (npx wrangler whoami).
# Exporta o D1 remoto, importa em SQLite isolado, roda integrity_check e
# foreign_key_check, gera manifesto com contagens (incl. schema_version e
# api_sync_state) e TESTA A RESTAURAÇÃO importando o mesmo dump em um
# segundo arquivo e comparando contagens. Arquive SQL + SQLite + restore +
# manifesto FORA do Git e mantenha segunda cópia.
#
# Melhorado pelo pacote de consenso Bob×GPT de 28/12/2026 (FK check,
# schema_version/api_sync_state no manifesto e restore test); ver
# docs/STORAGE-D1-2026-12-28.md.
set -euo pipefail
DB_NAME="${D1_DATABASE_NAME:-cerebro-hibrido-ponte-db}"
OUT_DIR="${1:-./d1-backup}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT_DIR"
SQL="$OUT_DIR/d1-${STAMP}.sql"; SQLITE="$OUT_DIR/d1-${STAMP}.sqlite"
RESTORE="$OUT_DIR/d1-${STAMP}-restore.sqlite"; MANIFEST="$OUT_DIR/d1-${STAMP}.manifest.json"
TABLES="orders debates stances decisions alerts idempotency_keys audit_log schema_version api_sync_state"

command -v npx >/dev/null && command -v sqlite3 >/dev/null && command -v python3 >/dev/null
npx wrangler whoami >/dev/null

echo "[1/6] Exportando D1 remoto: $DB_NAME"
npx wrangler d1 export "$DB_NAME" --remote --output "$SQL"
test -s "$SQL" || { echo "ERRO: export vazio" >&2; exit 10; }

echo "[2/6] Importando dump em SQLite isolado"
sqlite3 "$SQLITE" < "$SQL"

echo "[3/6] Verificando integridade e chaves estrangeiras"
CHECK="$(sqlite3 "$SQLITE" 'PRAGMA integrity_check;')"
test "$CHECK" = "ok" || { echo "ERRO integrity_check: $CHECK" >&2; exit 11; }
FK="$(sqlite3 "$SQLITE" 'PRAGMA foreign_key_check;')"
test -z "$FK" || { echo "ERRO foreign_key_check: $FK" >&2; exit 12; }

echo "[4/6] Gerando manifesto (contagens + schema_version + api_sync_state + SHA-256)"
python3 - "$SQLITE" "$SQL" "$MANIFEST" "$DB_NAME" <<'PY'
import hashlib,json,sqlite3,sys,datetime,pathlib
db_path,dump_path,manifest_path,db_name=sys.argv[1:]
con=sqlite3.connect(f"file:{pathlib.Path(db_path).resolve()}?mode=ro",uri=True)
tables=["orders","debates","stances","decisions","alerts","idempotency_keys","audit_log","schema_version","api_sync_state"]
counts={}
for t in tables:
 if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(t,)).fetchone(): raise SystemExit(f"ERRO: tabela ausente: {t}")
 counts[t]=con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
schema_version=con.execute("SELECT * FROM schema_version").fetchall()
api_sync_state=con.execute("SELECT * FROM api_sync_state").fetchall()
con.close()
m={"database":db_name,"created_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "dump_file":pathlib.Path(dump_path).name,"dump_sha256":hashlib.sha256(pathlib.Path(dump_path).read_bytes()).hexdigest(),
 "sqlite_file":pathlib.Path(db_path).name,"sqlite_sha256":hashlib.sha256(pathlib.Path(db_path).read_bytes()).hexdigest(),
 "integrity_check":"ok","foreign_key_check":"ok","counts":counts,
 "schema_version_rows":schema_version,"api_sync_state_rows":api_sync_state,"restore_test":"pending"}
pathlib.Path(manifest_path).write_text(json.dumps(m,indent=2,default=str)+"\n")
print(json.dumps(m,indent=2,default=str))
PY

echo "[5/6] Testando restauração em arquivo separado e comparando contagens"
sqlite3 "$RESTORE" < "$SQL"
CHECK="$(sqlite3 "$RESTORE" 'PRAGMA integrity_check;')"
test "$CHECK" = "ok" || { echo "ERRO integrity_check no restore: $CHECK" >&2; exit 13; }
FK="$(sqlite3 "$RESTORE" 'PRAGMA foreign_key_check;')"
test -z "$FK" || { echo "ERRO foreign_key_check no restore: $FK" >&2; exit 14; }
python3 - "$SQLITE" "$RESTORE" "$MANIFEST" <<'PY'
import sqlite3,sys,json,pathlib
a,b,man=sys.argv[1:]
x=sqlite3.connect(f"file:{a}?mode=ro",uri=True); y=sqlite3.connect(f"file:{b}?mode=ro",uri=True)
for t in ["orders","debates","stances","decisions","alerts","idempotency_keys","audit_log","schema_version","api_sync_state"]:
 ca=x.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone(); cb=y.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()
 if ca!=cb: raise SystemExit(f"ERRO: restore diverge em {t}: {ca} != {cb}")
x.close(); y.close()
p=pathlib.Path(man); d=json.loads(p.read_text()); d["restore_test"]="ok"; p.write_text(json.dumps(d,indent=2)+"\n")
print("restore_test: ok")
PY

echo "[6/6] Backup e restore isolado validados."
sha256sum "$SQL" "$SQLITE" "$RESTORE" "$MANIFEST"
echo "Arquive fora do Git e mantenha segunda cópia. NOTA: snapshot offline; não é failover HTTP automático."
