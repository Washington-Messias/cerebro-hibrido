#!/usr/bin/env python3
"""Verify checksum, decrypt with age and restore only into a named disposable test DB."""
from __future__ import annotations
import argparse, hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("backup",type=Path)
    p.add_argument("--confirm-restore",action="store_true")
    p.add_argument("--expected-database",required=True)
    a=p.parse_args()
    if not a.confirm_restore: p.error("Informe --confirm-restore.")
    if not (a.expected_database.startswith("cerebro_restore_test") or
            a.expected_database.startswith("cerebro_test")):
        p.error("Destino precisa ter prefixo cerebro_restore_test ou cerebro_test.")
    service=os.getenv("CEREBRO_RESTORE_PG_SERVICE")
    service_file=os.getenv("PGSERVICEFILE")
    identity=os.getenv("CEREBRO_BACKUP_AGE_IDENTITY")
    if not service or not service_file or not identity:
        p.error("Exige CEREBRO_RESTORE_PG_SERVICE, PGSERVICEFILE e CEREBRO_BACKUP_AGE_IDENTITY.")
    for binary in ("age","pg_restore","psql"):
        if not shutil.which(binary): p.error(f"Executável ausente: {binary}")
    manifest=Path(str(a.backup)+".sha256")
    if not manifest.exists(): p.error("Manifesto SHA-256 não encontrado.")
    expected=manifest.read_text().split()[0]
    actual=hashlib.sha256(a.backup.read_bytes()).hexdigest()
    if actual != expected: p.error("Checksum divergente; restauração cancelada.")
    env=os.environ.copy()
    with tempfile.TemporaryDirectory(prefix="cerebro-restore-") as tmp:
        dump=Path(tmp)/"restore.dump"
        try:
            with dump.open("wb") as f:
                subprocess.run(["age","-d","-i",identity,str(a.backup)],env=env,check=True,stdout=f)
            check=subprocess.run(["pg_restore","--list",str(dump)],env=env,check=True,capture_output=True,text=True)
            dbname=subprocess.run(["psql",f"service={service}","-Atc","SELECT current_database()"],
                                  env=env,check=True,capture_output=True,text=True).stdout.strip()
            if dbname != a.expected_database:
                p.error(f"Conexão apontou para {dbname!r}, não {a.expected_database!r}.")
            if not dbname.startswith(("cerebro_restore_test","cerebro_test")):
                p.error("Destino não é banco descartável.")
            tables=subprocess.run(
                ["psql",f"service={service}","-Atc",
                 "SELECT COUNT(*) FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema')"],
                env=env,check=True,capture_output=True,text=True
            ).stdout.strip()
            if tables != "0":
                p.error("Destino não está vazio; restauração cancelada.")
            subprocess.run(["pg_restore",f"--dbname=service={service}","--no-owner","--no-acl",
                            "--exit-on-error",str(dump)],env=env,check=True)
            print("Restore executado. Ainda é obrigatório validar schema, contagens, constraints, "
                  "testes funcionais e cadeia de auditoria com âncora externa.")
            return 0
        except subprocess.CalledProcessError as exc:
            print(f"Falha na restauração: {exc}",file=sys.stderr)
            return 2

if __name__=="__main__": raise SystemExit(main())
