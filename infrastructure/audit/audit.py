from __future__ import annotations
import hashlib, json, os
from infrastructure.database.database import transaction, connect

GENESIS = "0" * 64

def _is_postgres(path=None):
    return path is None and os.getenv("CEREBRO_BACKEND", "sqlite").lower() == "postgres"

def _canonical_hash(previous, event_type, actor, entity_type, entity_id, payload_json, created):
    material = "|".join([previous, event_type, actor, entity_type, str(entity_id),
                         payload_json, created])
    return hashlib.sha256(material.encode()).hexdigest()

def append_event(conn, event_type, actor, entity_type, entity_id, payload):
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if os.getenv("CEREBRO_BACKEND", "sqlite").lower() == "postgres":
        project_id = None
        if entity_type == "proposal":
            project = conn.execute(
                "SELECT project_id FROM proposals WHERE id=?", (entity_id,)
            ).fetchone()
            project_id = project["project_id"] if project else None
        row = conn.execute(
            """SELECT event_hash FROM audit_events
               WHERE project_id IS NOT DISTINCT FROM ?
               ORDER BY id DESC LIMIT 1""", (project_id,)
        ).fetchone()
        previous = row["event_hash"] if row else GENESIS
        created = conn.execute(
            """SELECT to_char(clock_timestamp() AT TIME ZONE 'UTC',
               'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')"""
        ).fetchone()[0]
        digest = _canonical_hash(previous, event_type, actor, entity_type,
                                 entity_id, canonical, created)
        conn.execute(
            """INSERT INTO audit_events
               (event_type,actor,entity_type,entity_id,payload_json,
                previous_hash,event_hash,created_at,project_id)
               VALUES(?,?,?,?,?,?,?,?,?)""",
            (event_type, actor, entity_type, str(entity_id), canonical,
             previous, digest, created, project_id),
        )
        return digest

    row = conn.execute("SELECT event_hash FROM audit_events ORDER BY id DESC LIMIT 1").fetchone()
    previous = row["event_hash"] if row else GENESIS
    created = conn.execute("SELECT strftime('%Y-%m-%dT%H:%M:%fZ','now')").fetchone()[0]
    digest = _canonical_hash(previous, event_type, actor, entity_type,
                             entity_id, canonical, created)
    cur = conn.execute("""INSERT INTO audit_events
      (event_type,actor,entity_type,entity_id,payload_json,previous_hash,event_hash,created_at)
      VALUES(?,?,?,?,?,?,?,?)""",
      (event_type,actor,entity_type,str(entity_id),canonical,previous,digest,created))
    return cur.lastrowid

def _verify_rows(rows, anchor_hash=None):
    previous_by_chain = {}
    count_by_chain = {}
    for row in rows:
        chain = row["project_id"] if "project_id" in row.keys() else None
        previous = previous_by_chain.get(chain, GENESIS)
        expected = _canonical_hash(previous, row["event_type"], row["actor"],
                                    row["entity_type"], row["entity_id"],
                                    row["payload_json"], row["created_at"])
        if row["previous_hash"] != previous or row["event_hash"] != expected:
            return False, f"Evento {row['id']}: cadeia ou conteúdo divergente."
        previous_by_chain[chain] = row["event_hash"]
        count_by_chain[chain] = count_by_chain.get(chain, 0) + 1
    if anchor_hash is not None:
        if len(previous_by_chain) != 1:
            return False, "Para validar uma âncora específica, informe o project_id da cadeia."
        last = next(iter(previous_by_chain.values()), GENESIS)
        if last != anchor_hash:
            return False, "Âncora externa divergente: possível truncamento ou substituição da cauda."
    return True, "Cadeia íntegra: 0 evento(s)." if not count_by_chain else "Cadeias íntegras: " + ", ".join(
        f"{key or 'global'}={count}" for key, count in sorted(count_by_chain.items(), key=lambda x: str(x[0]))
    ) + " evento(s)."

def verify_chain(path=None, anchor_hash=None, project_id=None):
    with connect(path, create=False) as conn:
        if _is_postgres(path):
            if project_id is None:
                rows = conn.execute("SELECT * FROM audit_events ORDER BY id").fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM audit_events WHERE project_id=? ORDER BY id", (project_id,)
                ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM audit_events ORDER BY id").fetchall()
    if anchor_hash is not None and _is_postgres(path) and project_id is None:
        return False, "Informe --project-id para validar uma âncora PostgreSQL específica."
    return _verify_rows(rows, anchor_hash)

def export_anchor(path=None, project_id=None):
    with connect(path, create=False) as conn:
        if _is_postgres(path):
            if project_id is not None:
                row = conn.execute(
                    "SELECT id,event_hash FROM audit_events WHERE project_id=? ORDER BY id DESC LIMIT 1",
                    (project_id,),
                ).fetchone()
                return {"project_id": project_id, "last_event_id": row["id"] if row else 0,
                        "last_event_hash": row["event_hash"] if row else GENESIS}
            rows = conn.execute(
                """SELECT project_id, MAX(id) AS last_event_id
                   FROM audit_events GROUP BY project_id ORDER BY project_id"""
            ).fetchall()
            anchors = {}
            for item in rows:
                row = conn.execute(
                    "SELECT event_hash FROM audit_events WHERE id=?", (item["last_event_id"],)
                ).fetchone()
                anchors[item["project_id"] or "__global__"] = {
                    "last_event_id": item["last_event_id"],
                    "last_event_hash": row["event_hash"],
                }
            return {"anchors": anchors}
        row = conn.execute("SELECT id,event_hash FROM audit_events ORDER BY id DESC LIMIT 1").fetchone()
    return {"last_event_id": row["id"] if row else 0,
            "last_event_hash": row["event_hash"] if row else GENESIS}
