#!/usr/bin/env python3
"""Consulta somente leitura de snapshot SQLite produzido pelo backup do D1."""
import argparse,json,sqlite3
p=argparse.ArgumentParser(); p.add_argument("snapshot"); p.add_argument("--table",choices=["orders","debates","stances","decisions","alerts","audit_log"],default="orders"); p.add_argument("--limit",type=int,default=100)
a=p.parse_args()
if not 1<=a.limit<=1000: p.error("--limit deve ficar entre 1 e 1000")
con=sqlite3.connect(f"file:{a.snapshot}?mode=ro",uri=True); con.row_factory=sqlite3.Row
rows=con.execute(f'SELECT * FROM "{a.table}" LIMIT ?', (a.limit,)).fetchall()
print(json.dumps([dict(x) for x in rows],ensure_ascii=False,indent=2)); con.close()
