from __future__ import annotations
import hashlib, json
from infrastructure.database.database import transaction, connect

GENESIS = "0" * 64

def append_event(conn, event_type, actor, entity_type, entity_id, payload):
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    row = conn.execute("SELECT event_hash FROM audit_events ORDER BY id DESC LIMIT 1").fetchone()
    previous = row["event_hash"] if row else GENESIS
    created = conn.execute("SELECT strftime('%Y-%m-%dT%H:%M:%fZ','now')").fetchone()[0]
    material = "|".join([previous,event_type,actor,entity_type,str(entity_id),canonical,created])
    digest = hashlib.sha256(material.encode()).hexdigest()
    cur = conn.execute("""INSERT INTO audit_events
      (event_type,actor,entity_type,entity_id,payload_json,previous_hash,event_hash,created_at)
      VALUES(?,?,?,?,?,?,?,?)""",
      (event_type,actor,entity_type,str(entity_id),canonical,previous,digest,created))
    return cur.lastrowid

def verify_chain(path=None, anchor_hash=None):
    with connect(path, create=False) as conn:
        rows = conn.execute("SELECT * FROM audit_events ORDER BY id").fetchall()
    previous = GENESIS
    for row in rows:
        material = "|".join([previous,row["event_type"],row["actor"],row["entity_type"],
          row["entity_id"],row["payload_json"],row["created_at"]])
        expected = hashlib.sha256(material.encode()).hexdigest()
        if row["previous_hash"] != previous or row["event_hash"] != expected:
            return False, f"Evento {row['id']}: cadeia ou conteúdo divergente."
        previous = row["event_hash"]
    if anchor_hash is not None and previous != anchor_hash:
        return False, "Âncora externa divergente: possível truncamento ou substituição da cauda."
    return True, f"Cadeia íntegra: {len(rows)} evento(s)."

def export_anchor(path=None):
    with connect(path, create=False) as conn:
        row = conn.execute("SELECT id,event_hash FROM audit_events ORDER BY id DESC LIMIT 1").fetchone()
    return {"last_event_id": row["id"] if row else 0,
            "last_event_hash": row["event_hash"] if row else GENESIS}
