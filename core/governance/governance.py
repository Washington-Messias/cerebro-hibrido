from __future__ import annotations

import hashlib
import json
import re
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from infrastructure.audit.audit import append_event
from infrastructure.database.database import connect, transaction


class GovernanceError(Exception):
    pass


TRANSITIONS = {
    "draft": {"under_review"},
    "under_review": {"awaiting_founder"},
    "awaiting_founder": {"approved", "rejected"},
    "approved": {"in_progress"},
    "in_progress": {"completed", "failed"},
    "rejected": set(),
    "completed": set(),
    "failed": set(),
}
VERDICTS = {"recommend", "approve_with_conditions", "reject", "needs_changes"}
PERIODS = {"monthly", "annual", "one_time"}
CONSENSUS_POSITIONS = {"consensus", "no_consensus"}
MAX_AMOUNT_CENTS = 100_000_000_000  # teto de sanidade: 1 bilhão na moeda da autorização
# Moedas aceitas neste beta. Código fora desta lista exige inclusão expressa
# e teste próprio; três letras maiúsculas, sozinhas, não provam moeda real.
SUPPORTED_CURRENCIES = {
    "ARS", "AUD", "BOB", "BRL", "CAD", "CHF", "CLP", "CNY", "COP",
    "EUR", "GBP", "JPY", "MXN", "PEN", "PYG", "USD", "UYU",
}


def _now(conn):
    return conn.execute("SELECT strftime('%Y-%m-%dT%H:%M:%fZ','now')").fetchone()[0]


def _date(value, field):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise GovernanceError(f"Data inválida em {field}; use AAAA-MM-DD.")


def _require_text(values, message):
    if any(not isinstance(x, str) or not x.strip() for x in values):
        raise GovernanceError(message)


def _proposal(conn, pid):
    row = conn.execute("SELECT * FROM proposals WHERE id=?", (pid,)).fetchone()
    if row is None:
        raise GovernanceError(f"Proposta {pid} não encontrada.")
    return row


def _transition(conn, pid, expected, target, actor, event, payload=None):
    if target not in TRANSITIONS.get(expected, set()):
        raise GovernanceError(f"Transição não permitida: {expected} -> {target}.")
    cur = conn.execute(
        "UPDATE proposals SET status=?,updated_at=? WHERE id=? AND status=?",
        (target, _now(conn), pid, expected),
    )
    if cur.rowcount != 1:
        raise GovernanceError("Estado mudou ou transição inválida; operação cancelada.")
    append_event(
        conn, event, actor, "proposal", pid,
        {"from": expected, "to": target, **(payload or {})},
    )


def _proposal_body(title, objective, benefit, risk, cost_estimate, scope,
                   success_criteria, project_id):
    body = dict(
        title=title, objective=objective, benefit=benefit, risk=risk,
        cost_estimate=cost_estimate, scope=scope,
        success_criteria=success_criteria, project_id=project_id,
    )
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return body, raw, hashlib.sha256(raw.encode()).hexdigest()


def create_proposal(title, objective, benefit, risk, cost_estimate, created_by="founder",
                    scope=None, success_criteria=None, project_id=None, path=None):
    _require_text(
        [title, objective, benefit, risk, cost_estimate, created_by, scope,
         success_criteria, project_id],
        "Todos os campos da proposta são obrigatórios, incluindo escopo, "
        "critérios de sucesso e projeto.",
    )
    _, raw, digest = _proposal_body(
        title, objective, benefit, risk, cost_estimate, scope, success_criteria, project_id
    )
    conn = transaction(path)
    try:
        now = _now(conn)
        cur = conn.execute(
            """INSERT INTO proposals(title,objective,benefit,risk,cost_estimate,scope,
              success_criteria,project_id,version,content_hash,status,created_by,created_at,updated_at)
              VALUES(?,?,?,?,?,?,?,?,1,?,'draft',?,?,?)""",
            (title, objective, benefit, risk, cost_estimate, scope, success_criteria,
             project_id, digest, created_by, now, now),
        )
        pid = cur.lastrowid
        conn.execute(
            "INSERT INTO proposal_versions VALUES(?,?,?,?,?,?)",
            (pid, 1, raw, digest, created_by, now),
        )
        append_event(conn, "proposal.created", created_by, "proposal", pid,
                     {"version": 1, "hash": digest})
        conn.commit()
        return pid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def revise_proposal(pid, title, objective, benefit, risk, cost_estimate, scope,
                    success_criteria, project_id, actor="muse", path=None):
    """Nova versão após parecer de correção/rejeição. Pareceres antigos ficam
    ligados à versão anterior e não liberam o envio da nova versão."""
    _require_text(
        [title, objective, benefit, risk, cost_estimate, scope, success_criteria,
         project_id, actor],
        "Todos os campos da revisão são obrigatórios.",
    )
    _, raw, digest = _proposal_body(
        title, objective, benefit, risk, cost_estimate, scope, success_criteria, project_id
    )
    conn = transaction(path)
    try:
        p = _proposal(conn, pid)
        if p["status"] not in {"draft", "under_review"}:
            raise GovernanceError("Só proposta em rascunho ou revisão pode ganhar nova versão.")
        if digest == p["content_hash"]:
            raise GovernanceError("Revisão idêntica à versão vigente; altere o conteúdo.")
        version = p["version"] + 1
        now = _now(conn)
        cur = conn.execute(
            """UPDATE proposals SET title=?,objective=?,benefit=?,risk=?,cost_estimate=?,
              scope=?,success_criteria=?,project_id=?,version=?,content_hash=?,
              status='under_review',updated_at=? WHERE id=? AND version=?""",
            (title, objective, benefit, risk, cost_estimate, scope, success_criteria,
             project_id, version, digest, now, pid, p["version"]),
        )
        if cur.rowcount != 1:
            raise GovernanceError("Versão mudou durante a revisão; operação cancelada.")
        conn.execute(
            "INSERT INTO proposal_versions VALUES(?,?,?,?,?,?)",
            (pid, version, raw, digest, actor, now),
        )
        append_event(conn, "proposal.revised", actor, "proposal", pid,
                     {"version": version, "hash": digest, "previous_version": p["version"]})
        conn.commit()
        return version
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_proposals(path=None):
    with connect(path, create=False) as c:
        return c.execute("SELECT * FROM proposals ORDER BY id DESC").fetchall()


def get_proposal(pid, path=None):
    with connect(path, create=False) as c:
        proposal = _proposal(c, pid)
        reviews = c.execute(
            "SELECT * FROM reviews WHERE proposal_id=? ORDER BY round,id", (pid,)
        ).fetchall()
        return proposal, reviews


def add_review(pid, agent, verdict, notes, path=None):
    agent = (agent or "").lower()
    if agent not in {"muse", "gpt"}:
        raise GovernanceError("Agente deve ser muse ou gpt.")
    if verdict not in VERDICTS:
        raise GovernanceError("Veredito inválido.")
    _require_text([notes], "Parecer sem conteúdo.")
    conn = transaction(path)
    try:
        p = _proposal(conn, pid)
        if p["status"] not in {"draft", "under_review"}:
            raise GovernanceError("Pareceres só podem ser registrados antes do envio ao fundador.")
        latest = conn.execute(
            """SELECT verdict FROM reviews WHERE proposal_id=? AND agent=?
               AND proposal_version=? ORDER BY id DESC LIMIT 1""",
            (pid, agent, p["version"]),
        ).fetchone()
        if latest and latest["verdict"] in {"reject", "needs_changes"}:
            raise GovernanceError(
                "Este agente pediu correção/rejeitou a versão vigente. "
                "Revise a proposta para uma nova versão antes de novo parecer."
            )
        if p["status"] == "draft":
            _transition(conn, pid, "draft", "under_review", agent, "proposal.review_started")
        round_no = conn.execute(
            "SELECT COALESCE(MAX(round),0)+1 FROM reviews WHERE proposal_id=?", (pid,)
        ).fetchone()[0]
        conn.execute(
            """INSERT INTO reviews(proposal_id,proposal_version,proposal_hash,round,agent,verdict,notes,created_at)
              VALUES(?,?,?,?,?,?,?,?)""",
            (pid, p["version"], p["content_hash"], round_no, agent, verdict, notes, _now(conn)),
        )
        append_event(
            conn, "proposal.reviewed", agent, "proposal", pid,
            {"round": round_no, "version": p["version"], "hash": p["content_hash"],
             "verdict": verdict},
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _latest_by_agent(conn, table, pid):
    rows = conn.execute(
        f"SELECT * FROM {table} WHERE proposal_id=? ORDER BY id DESC", (pid,)
    ).fetchall()
    latest = {}
    for row in rows:
        latest.setdefault(row["agent"], row)
    return latest


def record_consensus(pid, agent, position, notes, path=None):
    """Registra, sem sobrescrever, a posição explícita de um agente sobre
    consenso técnico/operacional na versão vigente da proposta."""
    agent = (agent or "").lower()
    if agent not in {"muse", "gpt"}:
        raise GovernanceError("Agente deve ser muse ou gpt.")
    if position not in CONSENSUS_POSITIONS:
        raise GovernanceError("Posição deve ser consensus ou no_consensus.")
    _require_text([notes], "Registro de consenso sem conteúdo.")
    conn = transaction(path)
    try:
        p = _proposal(conn, pid)
        if p["status"] != "under_review":
            raise GovernanceError("Consenso só pode ser registrado durante a revisão.")
        reviews = _latest_by_agent(conn, "reviews", pid)
        if set(reviews) != {"muse", "gpt"} or any(
            r["proposal_version"] != p["version"] or r["proposal_hash"] != p["content_hash"]
            for r in reviews.values()
        ):
            raise GovernanceError("Exige pareceres vigentes de Muse e GPT antes do consenso.")
        if position == "consensus" and any(
            r["verdict"] in {"reject", "needs_changes"} for r in reviews.values()
        ):
            raise GovernanceError(
                "Não há consenso registrável com rejeição ou pedido de alteração vigente."
            )
        cur = conn.execute(
            """INSERT INTO consensus_records
              (proposal_id,proposal_version,proposal_hash,agent,position,notes,created_at)
              VALUES(?,?,?,?,?,?,?)""",
            (pid, p["version"], p["content_hash"], agent, position, notes, _now(conn)),
        )
        append_event(
            conn, "proposal.consensus_recorded", agent, "proposal", pid,
            {"record_id": cur.lastrowid, "position": position,
             "version": p["version"], "hash": p["content_hash"]},
        )
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_consensus(pid, path=None):
    with connect(path, create=False) as c:
        _proposal(c, pid)
        return c.execute(
            "SELECT * FROM consensus_records WHERE proposal_id=? ORDER BY id", (pid,)
        ).fetchall()


def submit_for_decision(pid, actor="muse", path=None, *, founder_impasse=False,
                        impasse_reason=""):
    conn = transaction(path)
    try:
        p = _proposal(conn, pid)
        if p["status"] != "under_review":
            raise GovernanceError("Somente proposta em revisão pode ser enviada.")
        latest = _latest_by_agent(conn, "reviews", pid)
        if set(latest) != {"muse", "gpt"}:
            raise GovernanceError("Exige parecer independente de Muse e GPT.")
        if any(
            r["proposal_version"] != p["version"] or r["proposal_hash"] != p["content_hash"]
            for r in latest.values()
        ):
            raise GovernanceError("Parecer desatualizado: revisar a versão vigente.")
        consensus = _latest_by_agent(conn, "consensus_records", pid)
        current_consensus = {
            agent: row for agent, row in consensus.items()
            if row["proposal_version"] == p["version"]
            and row["proposal_hash"] == p["content_hash"]
        }
        # IDs de tabelas diferentes não são comparáveis; a sequência global
        # é o id do evento de auditoria gravado na mesma transação.
        latest_review_event = conn.execute(
            """SELECT COALESCE(MAX(id),0) FROM audit_events
               WHERE event_type='proposal.reviewed'
                 AND entity_type='proposal' AND entity_id=?""",
            (str(pid),),
        ).fetchone()[0]
        consensus_events = {}
        for row in conn.execute(
            """SELECT id,payload_json FROM audit_events
               WHERE event_type='proposal.consensus_recorded'
                 AND entity_type='proposal' AND entity_id=? ORDER BY id""",
            (str(pid),),
        ):
            consensus_events[json.loads(row["payload_json"])["record_id"]] = row["id"]
        has_consensus = (
            set(current_consensus) == {"muse", "gpt"}
            and all(r["position"] == "consensus" for r in current_consensus.values())
            # Novo parecer de qualquer agente invalida logicamente consensos
            # anteriores: os dois precisam registrar consenso depois dele.
            and all(consensus_events.get(r["id"], 0) > latest_review_event for r in current_consensus.values())
            and not any(r["verdict"] in {"reject", "needs_changes"} for r in latest.values())
        )
        if founder_impasse:
            _require_text([impasse_reason], "Impasse ao fundador exige motivo registrado.")
            if has_consensus:
                raise GovernanceError("Há consenso vigente; envie pelo fluxo normal.")
            event = "proposal.impasse_submitted"
            payload = {"version": p["version"], "hash": p["content_hash"],
                       "impasse_reason": impasse_reason}
        else:
            if any(r["verdict"] in {"reject", "needs_changes"} for r in latest.values()):
                raise GovernanceError("Há rejeição ou pedido de alteração.")
            if not has_consensus:
                raise GovernanceError(
                    "Sem consenso técnico/operacional registrado dos dois agentes; "
                    "debata, revise ou encaminhe o impasse ao fundador."
                )
            event = "proposal.submitted"
            payload = {"version": p["version"], "hash": p["content_hash"],
                       "consensus": True}
        _transition(conn, pid, "under_review", "awaiting_founder", actor, event, payload)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def decide(pid, decision, founder, notes, path=None):
    if decision not in {"approve", "reject"}:
        raise GovernanceError("Decisão deve ser approve ou reject.")
    _require_text([founder, notes], "Fundador e justificativa obrigatórios.")
    conn = transaction(path)
    try:
        p = _proposal(conn, pid)
        if p["status"] != "awaiting_founder":
            raise GovernanceError("Proposta não aguarda decisão.")
        target = "approved" if decision == "approve" else "rejected"
        now = _now(conn)
        cur = conn.execute(
            """UPDATE proposals SET status=?,decision_by=?,decision_at=?,decision_notes=?,updated_at=?
              WHERE id=? AND status='awaiting_founder' AND version=? AND content_hash=?""",
            (target, founder, now, notes, now, pid, p["version"], p["content_hash"]),
        )
        if cur.rowcount != 1:
            raise GovernanceError("Concorrência ou versão divergente; decisão cancelada.")
        append_event(
            conn, "proposal.decided", founder, "proposal", pid,
            {"decision": decision, "version": p["version"], "hash": p["content_hash"],
             "notes": notes},
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def start_execution(pid, actor="muse", path=None):
    _require_text([actor], "Ator obrigatório.")
    conn = transaction(path)
    try:
        _proposal(conn, pid)
        _transition(conn, pid, "approved", "in_progress", actor, "proposal.execution_started")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def finish_execution(pid, summary, success=True, actor="muse", path=None):
    _require_text([summary, actor], "Resumo do resultado e ator obrigatórios.")
    conn = transaction(path)
    try:
        _proposal(conn, pid)
        target = "completed" if success else "failed"
        _transition(
            conn, pid, "in_progress", target, actor, "proposal.execution_finished",
            {"summary": summary},
        )
        conn.execute("UPDATE proposals SET result_summary=? WHERE id=?", (summary, pid))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _validate_window(start, end, *, end_required=True):
    first = _date(start, "valid_from")
    if end is None:
        if end_required:
            raise GovernanceError("valid_until é obrigatório nesta autorização.")
        return first, None
    last = _date(end, "valid_until")
    if last < first:
        raise GovernanceError("Validade final anterior à inicial.")
    return first, last


def authorize_provider(provider, service, product, purpose, mode, valid_from, valid_until,
                       founder, approval_reference, path=None, *, review_due=None,
                       conditions=""):
    """Autorização de provedor.

    Ajuste aprovado por Washington em 24/12/2026: provedor gratuito pode ser
    permanente (valid_until=None), com revisão periódica registrada em
    review_due. Provedor pago exige validade final.
    """
    _require_text(
        [provider, service, product, purpose, founder, approval_reference],
        "Identificação, finalidade, fundador e referência de aprovação obrigatórios.",
    )
    if mode not in {"free", "paid"}:
        raise GovernanceError("Modo inválido.")
    _validate_window(valid_from, valid_until, end_required=(mode == "paid"))
    if mode == "free" and valid_until is None and not review_due:
        raise GovernanceError(
            "Provedor gratuito permanente exige data de revisão periódica (review_due)."
        )
    if review_due:
        _date(review_due, "review_due")
    conn = transaction(path)
    try:
        cur = conn.execute(
            """INSERT INTO provider_authorizations
              (provider,service,product,purpose,mode,valid_from,valid_until,review_due,
               conditions,founder,approval_reference,created_at)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (provider, service, product, purpose, mode, valid_from, valid_until,
             review_due, conditions or "", founder, approval_reference, _now(conn)),
        )
        aid = cur.lastrowid
        append_event(
            conn, "finance.provider_authorized", founder, "provider_authorization", aid,
            {"provider": provider, "service": service, "product": product, "mode": mode,
             "valid_from": valid_from, "valid_until": valid_until,
             "review_due": review_due, "approval_reference": approval_reference},
        )
        conn.commit()
        return aid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def check_provider_authorization(provider, service, product, purpose=None, mode=None,
                                 on_date=None, path=None):
    day = on_date or date.today().isoformat()
    _date(day, "on_date")
    with connect(path, create=False) as conn:
        rows = conn.execute(
            """SELECT * FROM provider_authorizations
               WHERE provider=? AND service=? AND product=? AND status='active'
               AND valid_from<=? AND (valid_until IS NULL OR valid_until>=?)
               ORDER BY id DESC""",
            (provider, service, product, day, day),
        ).fetchall()
    for row in rows:
        if purpose is not None and row["purpose"] != purpose:
            continue
        if mode is not None and row["mode"] != mode:
            continue
        # Revisão periódica vencida suspende o uso até nova revisão/decisão.
        # A data review_due é o último dia válido para concluir a revisão.
        if row["review_due"] and day > row["review_due"]:
            continue
        return row
    return None


def revoke_provider_authorization(authorization_id, founder, reason, path=None):
    _require_text([founder, reason], "Fundador e motivo da revogação obrigatórios.")
    conn = transaction(path)
    try:
        cur = conn.execute(
            """UPDATE provider_authorizations
               SET status='revoked',revoked_by=?,revoked_at=?,revoke_reason=?
               WHERE id=? AND status='active'""",
            (founder, _now(conn), reason, authorization_id),
        )
        if cur.rowcount != 1:
            raise GovernanceError("Autorização de provedor ativa não encontrada.")
        append_event(conn, "finance.provider_revoked", founder,
                     "provider_authorization", authorization_id, {"reason": reason})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def parse_cents(value):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise GovernanceError("Valor monetário inválido.")
    if not amount.is_finite() or amount <= 0:
        raise GovernanceError("Valor deve ser finito e maior que zero.")
    cents = amount * 100
    if cents != cents.to_integral_value():
        raise GovernanceError("Use no máximo duas casas decimais.")
    result = int(cents)
    if result > MAX_AMOUNT_CENTS:
        raise GovernanceError("Valor acima do teto de sanidade do MVP.")
    return result


def _currency(value):
    currency = (value or "").upper()
    if currency not in SUPPORTED_CURRENCIES:
        raise GovernanceError(
            "Moeda não suportada neste beta; use uma de: "
            + ", ".join(sorted(SUPPORTED_CURRENCIES)) + "."
        )
    return currency


def authorize_expense(provider_authorization_id, purpose, amount_limit, currency,
                      billing_period, valid_from, valid_until, founder, requester,
                      expected_benefit, payment_method_reference, approval_reference,
                      path=None):
    cents = parse_cents(amount_limit)
    currency = _currency(currency)
    if billing_period not in PERIODS:
        raise GovernanceError("Período deve ser monthly, annual ou one_time.")
    _require_text(
        [purpose, valid_from, valid_until, founder, requester, expected_benefit,
         payment_method_reference, approval_reference],
        "Campos da autorização de despesa incompletos.",
    )
    _validate_window(valid_from, valid_until)
    conn = transaction(path)
    try:
        provider = conn.execute(
            "SELECT * FROM provider_authorizations WHERE id=? AND status='active'",
            (provider_authorization_id,),
        ).fetchone()
        if not provider or provider["mode"] != "paid":
            raise GovernanceError(
                "Bloqueado: autorização específica de provedor pago não encontrada."
            )
        if purpose != provider["purpose"]:
            raise GovernanceError(
                "Finalidade da despesa difere da finalidade autorizada do provedor."
            )
        if valid_from < provider["valid_from"] or (
            provider["valid_until"] and valid_until > provider["valid_until"]
        ):
            raise GovernanceError("Validade da despesa fora da autorização do provedor.")
        if provider["review_due"] and valid_until > provider["review_due"]:
            raise GovernanceError(
                "Despesa ultrapassa a data de revisão do provedor; revise antes."
            )
        cur = conn.execute(
            """INSERT INTO expense_authorizations
              (provider_authorization_id,purpose,amount_limit_cents,currency,billing_period,
               valid_from,valid_until,requester,expected_benefit,payment_method_reference,
               approval_reference,founder,auto_renew,created_at)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?,0,?)""",
            (provider_authorization_id, purpose, cents, currency, billing_period,
             valid_from, valid_until, requester, expected_benefit,
             payment_method_reference, approval_reference, founder, _now(conn)),
        )
        aid = cur.lastrowid
        append_event(
            conn, "finance.expense_authorized", founder, "expense_authorization", aid,
            {"limit_cents": cents, "currency": currency, "billing_period": billing_period,
             "auto_renew": False, "approval_reference": approval_reference},
        )
        conn.commit()
        return aid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def revoke_expense_authorization(authorization_id, founder, reason, path=None):
    _require_text([founder, reason], "Fundador e motivo da revogação obrigatórios.")
    conn = transaction(path)
    try:
        cur = conn.execute(
            """UPDATE expense_authorizations
               SET status='revoked',revoked_by=?,revoked_at=?,revoke_reason=?
               WHERE id=? AND status='active'""",
            (founder, _now(conn), reason, authorization_id),
        )
        if cur.rowcount != 1:
            raise GovernanceError("Autorização de despesa ativa não encontrada.")
        append_event(conn, "finance.expense_revoked", founder,
                     "expense_authorization", authorization_id, {"reason": reason})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _billing_period_key(auth, day):
    start = _date(auth["valid_from"], "valid_from")
    current = _date(day, "on_date")
    if auth["billing_period"] == "one_time":
        return "one_time"
    if current < start:
        raise GovernanceError("Data anterior ao início da autorização.")
    if auth["billing_period"] == "monthly":
        index = (current.year - start.year) * 12 + current.month - start.month
        while index > 0:
            year = start.year + (start.month - 1 + index) // 12
            month = (start.month - 1 + index) % 12 + 1
            anchor = date(year, month, min(start.day, monthrange(year, month)[1]))
            if current < anchor:
                index -= 1
            else:
                break
        year = start.year + (start.month - 1 + index) // 12
        month = (start.month - 1 + index) % 12 + 1
        return f"{year:04d}-{month:02d}"
    if auth["billing_period"] == "annual":
        years = current.year - start.year
        anniversary_day = min(start.day, monthrange(start.year + years, start.month)[1])
        anniversary = date(start.year + years, start.month, anniversary_day)
        if current < anniversary:
            years -= 1
        return str(start.year + years)
    raise GovernanceError("Período de cobrança desconhecido.")


def _record_financial_block(authorization_id, reason, actor, details, path):
    """Registra o bloqueio e enfileira o aviso ao Bob em transação própria, para o
    registro sobreviver ao rollback da operação bloqueada."""
    conn = transaction(path)
    try:
        cur = conn.execute(
            """INSERT INTO financial_blocks(authorization_id,reason,actor,notified_to,notification_status,details,created_at)
               VALUES(?,?,?,'bob','pending_local',?,?)""",
            (authorization_id, reason, actor, details, _now(conn)),
        )
        block_id = cur.lastrowid
        append_event(
            conn, "finance.blocked", actor, "expense_authorization",
            authorization_id or 0,
            {"block_id": block_id, "reason": reason, "notified_to": "bob",
             "notification_status": "pending_local"},
        )
        conn.commit()
        return block_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_financial_blocks(path=None):
    with connect(path, create=False) as conn:
        return conn.execute(
            "SELECT * FROM financial_blocks ORDER BY id DESC"
        ).fetchall()


def reserve_expense(authorization_id, amount, currency, purpose, idempotency_key,
                    on_date=None, path=None, *, actor="orchestrator", expires_at=None):
    cents = parse_cents(amount)
    currency = _currency(currency)
    _require_text([idempotency_key, purpose, actor],
                  "Chave idempotente, finalidade e ator obrigatórios.")
    day = on_date or date.today().isoformat()
    _date(day, "on_date")
    expiry = expires_at or (_date(day, "on_date") + timedelta(days=7)).isoformat()
    _date(expiry, "expires_at")
    if expiry < day:
        raise GovernanceError("expires_at anterior à data da reserva.")

    def blocked(reason):
        block_id = _record_financial_block(
            authorization_id, reason, actor,
            f"amount_cents={cents} currency={currency} purpose={purpose} date={day}",
            path,
        )
        raise GovernanceError(
            f"BLOQUEADO: {reason} Bloqueio #{block_id} registrado; aviso ao Bob pendente na fila local."
        )

    conn = transaction(path)
    try:
        auth = conn.execute(
            "SELECT * FROM expense_authorizations WHERE id=?", (authorization_id,)
        ).fetchone()
        if not auth or auth["status"] != "active":
            conn.rollback()
            blocked("autorização de despesa inativa ou inexistente.")
        if not (auth["valid_from"] <= day <= auth["valid_until"]):
            conn.rollback()
            blocked("autorização de despesa fora da validade.")
        if currency != auth["currency"] or purpose != auth["purpose"]:
            conn.rollback()
            blocked("moeda ou finalidade não corresponde à autorização.")
        provider = conn.execute(
            "SELECT * FROM provider_authorizations WHERE id=?",
            (auth["provider_authorization_id"],),
        ).fetchone()
        if (
            not provider
            or provider["status"] != "active"
            or provider["mode"] != "paid"
            or provider["purpose"] != auth["purpose"]
            or not (provider["valid_from"] <= day)
            or (provider["valid_until"] and day > provider["valid_until"])
            or (provider["review_due"] and day > provider["review_due"])
        ):
            conn.rollback()
            blocked("provedor revogado, expirado ou incompatível com a despesa.")

        # Reservas vencidas liberam o teto antes da soma.
        stale = conn.execute(
            """SELECT id FROM expense_ledger
               WHERE authorization_id=? AND state='reserved'
               AND expires_at IS NOT NULL AND expires_at<?""",
            (authorization_id, day),
        ).fetchall()
        for row in stale:
            conn.execute(
                """UPDATE expense_ledger
                   SET state='released',settled_by='orchestrator',
                       settle_reason='reserva expirada',updated_at=?
                   WHERE id=? AND state='reserved'""",
                (_now(conn), row["id"]),
            )
            append_event(conn, "finance.expense_released", "orchestrator",
                         "expense_reservation", row["id"], {"reason": "expired"})

        existing = conn.execute(
            "SELECT * FROM expense_ledger WHERE idempotency_key=?", (idempotency_key,)
        ).fetchone()
        if existing:
            same = (
                existing["authorization_id"] == authorization_id
                and existing["amount_cents"] == cents
                and existing["currency"] == currency
                and existing["purpose"] == purpose
            )
            if same and existing["state"] in {"reserved", "consumed"}:
                conn.commit()
                return existing["id"]
            conn.rollback()
            if same:
                blocked(
                    "chave idempotente já encerrada (liberada/expirada); "
                    "use uma nova chave para nova tentativa."
                )
            blocked("chave idempotente já usada com dados diferentes.")

        period_key = _billing_period_key(auth, day)
        total = conn.execute(
            """SELECT COALESCE(SUM(CASE WHEN state='consumed'
                    THEN COALESCE(actual_amount_cents, amount_cents)
                    ELSE amount_cents END),0)
               FROM expense_ledger
               WHERE authorization_id=? AND period_key=?
               AND state IN ('reserved','consumed')""",
            (authorization_id, period_key),
        ).fetchone()[0]
        if total + cents > auth["amount_limit_cents"]:
            conn.rollback()
            blocked("teto acumulado da autorização seria excedido.")

        now = _now(conn)
        cur = conn.execute(
            """INSERT INTO expense_ledger
              (authorization_id,idempotency_key,amount_cents,period_key,currency,
               purpose,state,expires_at,created_at,updated_at)
              VALUES(?,?,?,?,?,?,'reserved',?,?,?)""",
            (authorization_id, idempotency_key, cents, period_key, currency,
             purpose, expiry, now, now),
        )
        rid = cur.lastrowid
        append_event(
            conn, "finance.expense_reserved", actor, "expense_reservation", rid,
            {"authorization_id": authorization_id, "amount_cents": cents,
             "currency": currency, "period_key": period_key, "expires_at": expiry},
        )
        conn.commit()
        return rid
    except GovernanceError:
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def settle_expense(reservation_id, consumed=True, path=None, *, actual_amount=None,
                   actor="orchestrator", reason="", on_date=None):
    _require_text([actor], "Ator obrigatório.")
    day = on_date or date.today().isoformat()
    _date(day, "on_date")
    conn = transaction(path)
    try:
        row = conn.execute(
            "SELECT * FROM expense_ledger WHERE id=?", (reservation_id,)
        ).fetchone()
        if not row or row["state"] != "reserved":
            raise GovernanceError("Reserva inexistente ou já encerrada.")
        if row["expires_at"] and day > row["expires_at"]:
            conn.execute(
                """UPDATE expense_ledger
                   SET state='released',actual_amount_cents=0,settled_by='orchestrator',
                       settle_reason='reserva expirada antes da liquidação',updated_at=?
                   WHERE id=? AND state='reserved'""",
                (_now(conn), reservation_id),
            )
            append_event(conn, "finance.expense_released", "orchestrator",
                         "expense_reservation", reservation_id,
                         {"reason": "expired_before_settlement", "on_date": day})
            conn.commit()
            raise GovernanceError(
                "Reserva expirada antes da liquidação; teto liberado, nada consumido."
            )
        if consumed:
            actual_cents = (
                parse_cents(actual_amount) if actual_amount is not None
                else row["amount_cents"]
            )
            if actual_cents > row["amount_cents"]:
                raise GovernanceError(
                    "Valor real maior que o reservado exige nova reserva/autorização."
                )
            state = "consumed"
        else:
            actual_cents = 0
            state = "released"
        cur = conn.execute(
            """UPDATE expense_ledger
               SET state=?,actual_amount_cents=?,settled_by=?,settle_reason=?,updated_at=?
               WHERE id=? AND state='reserved'""",
            (state, actual_cents, actor, reason or "", _now(conn), reservation_id),
        )
        if cur.rowcount != 1:
            raise GovernanceError("Reserva mudou durante a liquidação; operação cancelada.")
        append_event(
            conn, f"finance.expense_{state}", actor, "expense_reservation",
            reservation_id,
            {"actual_amount_cents": actual_cents, "reason": reason or ""},
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
