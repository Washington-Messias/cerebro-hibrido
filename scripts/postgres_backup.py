#!/usr/bin/env python3
"""Encrypted logical backup using pg_dump + age; no DSN or password on command line."""
from __future__ import annotations
import argparse, hashlib, os, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

def run(args, *, env=None):
    return subprocess.run(args, env=env, check=True, capture_output=True, text=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir", default="backups")
    p.add_argument("--confirm-backup", action="store_true")
    a=p.parse_args()
    if not a.confirm_backup:
        p.error("Informe --confirm-backup.")
    service=os.getenv("CEREBRO_PG_SERVICE")
    service_file=os.getenv("PGSERVICEFILE")
    recipient=os.getenv("CEREBRO_BACKUP_AGE_RECIPIENT")
    if not service or not service_file or not recipient:
        p.error("Exige CEREBRO_PG_SERVICE, PGSERVICEFILE e CEREBRO_BACKUP_AGE_RECIPIENT.")
    for binary in ("pg_dump","age"):
        if not shutil.which(binary): p.error(f"Executável ausente: {binary}")
    out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    raw=out/f"cerebro-{stamp}.dump"
    encrypted=out/f"cerebro-{stamp}.dump.age"
    env=os.environ.copy()
    try:
        run(["pg_dump",f"--dbname=service={service}","--format=custom","--no-owner","--no-acl","--file",str(raw)],env=env)
        run(["age","-r",recipient,"-o",str(encrypted),str(raw)],env=env)
        digest=hashlib.sha256(encrypted.read_bytes()).hexdigest()
        manifest=encrypted.with_suffix(encrypted.suffix+".sha256")
        manifest.write_text(f"{digest}  {encrypted.name}\n",encoding="utf-8")
        raw.unlink()
        print(f"Backup criptografado: {encrypted}")
        print(f"SHA-256: {digest}")
        print(f"Manifesto: {manifest}")
        return 0
    except subprocess.CalledProcessError as exc:
        raw.unlink(missing_ok=True); encrypted.unlink(missing_ok=True)
        print("Falha no backup; artefatos parciais removidos.",file=sys.stderr)
        if exc.stderr: print(exc.stderr[-1000:],file=sys.stderr)
        return 2

if __name__=="__main__": raise SystemExit(main())
