"""Fila de ordens: consenso Bob×GPT -> orquestrador -> Bob designa -> blocos/qualidade.
APIs Claude/GPT em segundo plano; executores atuais: bots Gemini/Groq e bots de projeto."""
from __future__ import annotations
import sqlite3
from pathlib import Path
STATES=("aguardando_consenso","aguardando_bob","designada","executando","qualidade","correcao","concluida","escalada")
def _conn(path):
    c=sqlite3.connect(path);c.row_factory=sqlite3.Row
    c.executescript("""CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY,title TEXT,plan TEXT,consensus INTEGER,state TEXT);
    CREATE TABLE IF NOT EXISTS blocks(id INTEGER PRIMARY KEY,order_id INTEGER,title TEXT,assignee TEXT,acceptance TEXT,state TEXT,cycles INTEGER DEFAULT 0,evidence TEXT);""")
    return c
def create_order(path,title,plan,consensus):
    with _conn(path) as c:
        cur=c.execute("INSERT INTO orders(title,plan,consensus,state) VALUES(?,?,?,?)",
            (title,plan,1 if consensus else 0,"aguardando_bob" if consensus else "aguardando_consenso"))
        return cur.lastrowid
def add_block(path,order_id,title,acceptance):
    with _conn(path) as c:
        if c.execute("SELECT consensus FROM orders WHERE id=?",(order_id,)).fetchone()[0]!=1:
            raise ValueError("Sem consenso Bob×GPT ou determinação de Washington, nada entra na fila.")
        return c.execute("INSERT INTO blocks(order_id,title,acceptance,state) VALUES(?,?,?,'aguardando_bob')",(order_id,title,acceptance)).lastrowid
def designate(path,block_id,assignee):
    with _conn(path) as c:c.execute("UPDATE blocks SET assignee=?,state='designada' WHERE id=?",(assignee,block_id))
def quality(path,block_id,approved,evidence):
    with _conn(path) as c:
        c.execute("UPDATE blocks SET state=?,evidence=?,cycles=cycles+1 WHERE id=?",
            ("concluida" if approved else "correcao",evidence,block_id))
