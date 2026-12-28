#!/usr/bin/env python3
import argparse,datetime,hashlib,json,pathlib,sqlite3
p=argparse.ArgumentParser()
p.add_argument("sqlite_file"); p.add_argument("--output",required=True); a=p.parse_args()
f=pathlib.Path(a.sqlite_file); c=sqlite3.connect(f"file:{f.resolve()}?mode=ro",uri=True)
tables=["orders","debates","stances","decisions","audit_log"]; counts={}
for t in tables:
 if not c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(t,)).fetchone(): raise SystemExit("missing "+t)
 counts[t]=c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
integrity=c.execute("PRAGMA integrity_check").fetchone()[0]; fk=c.execute("PRAGMA foreign_key_check").fetchall(); c.close()
if integrity!="ok" or fk: raise SystemExit("integrity/FK validation failed")
m={"snapshot_type":"logical_export_not_live_query","created_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
"sqlite_file":f.name,"sqlite_sha256":hashlib.sha256(f.read_bytes()).hexdigest(),
"integrity_check":integrity,"foreign_key_check":"ok","counts":counts}
pathlib.Path(a.output).write_text(json.dumps(m,indent=2)+"\n"); print(json.dumps(m,indent=2))
