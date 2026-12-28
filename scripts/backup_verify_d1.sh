#!/usr/bin/env bash
set -euo pipefail
DB_NAME="${D1_DATABASE_NAME:-cerebro-hibrido-ponte-db}"
OUT_DIR="${1:-./d1-pre-cutover-backup}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT_DIR"
SQL="$OUT_DIR/d1-${STAMP}.sql"; SQLITE="$OUT_DIR/d1-${STAMP}.sqlite"; MANIFEST="$OUT_DIR/d1-${STAMP}.manifest.json"
echo "[1/5] Exportando D1 remoto: $DB_NAME"
npx wrangler d1 export "$DB_NAME" --remote --output "$SQL"
test -s "$SQL" || { echo "ERRO: export vazio" >&2; exit 10; }
echo "[2/5] Importando dump em SQLite temporário local"
sqlite3 "$SQLITE" < "$SQL"
echo "[3/5] Verificando integridade"
CHECK="$(sqlite3 "$SQLITE" 'PRAGMA integrity_check;')"
test "$CHECK" = "ok" || { echo "ERRO integrity_check: $CHECK" >&2; exit 11; }
echo "[4/5] Gerando contagens e SHA-256"
python3 - "$SQLITE" "$SQL" "$MANIFEST" "$DB_NAME" <<'PY2'
import hashlib,json,sqlite3,sys,datetime,pathlib
db_path,dump_path,manifest_path,db_name=sys.argv[1:]
con=sqlite3.connect(f"file:{pathlib.Path(db_path).resolve()}?mode=ro",uri=True)
tables=["orders","debates","stances","decisions","alerts","idempotency_keys","audit_log"]
counts={}
for t in tables:
 if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(t,)).fetchone(): raise SystemExit(f"ERRO: tabela ausente: {t}")
 counts[t]=con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
con.close()
m={"database":db_name,"created_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"dump_file":pathlib.Path(dump_path).name,"sha256":hashlib.sha256(pathlib.Path(dump_path).read_bytes()).hexdigest(),"integrity_check":"ok","counts":counts}
pathlib.Path(manifest_path).write_text(json.dumps(m,indent=2)+"\n")
print(json.dumps(m,indent=2))
PY2
echo "[5/5] Backup validado. Preserve SQL + SQLite + manifesto fora do repositório."
echo "NOTA: snapshot offline; não é failover HTTP automático."
