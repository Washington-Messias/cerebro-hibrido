from __future__ import annotations

import argparse
import json
import sqlite3
import sys

from core.governance.governance import (
    GovernanceError,
    add_review,
    authorize_expense,
    authorize_provider,
    check_provider_authorization,
    create_proposal,
    decide,
    finish_execution,
    get_proposal,
    list_consensus,
    list_financial_blocks,
    list_proposals,
    record_consensus,
    reserve_expense,
    revise_proposal,
    revoke_expense_authorization,
    revoke_provider_authorization,
    settle_expense,
    start_execution,
    submit_for_decision,
)
from infrastructure.audit.audit import export_anchor, verify_chain
from infrastructure.database.database import connect, initialize, database_info


def _proposal_fields(parser):
    for name in ("title", "objective", "benefit", "risk", "cost", "scope",
                 "success-criteria", "project-id"):
        parser.add_argument("--" + name, required=True)


def parser():
    p = argparse.ArgumentParser(prog="cerebro", description="MVP local do Cérebro Híbrido")
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("init")
    s.add_parser("status")

    q = s.add_parser("proposal")
    qs = q.add_subparsers(dest="sub", required=True)
    create = qs.add_parser("create")
    _proposal_fields(create)
    create.add_argument("--created-by", default="Washington")
    revise = qs.add_parser("revise")
    revise.add_argument("id", type=int)
    _proposal_fields(revise)
    revise.add_argument("--actor", default="muse")
    qs.add_parser("list")
    show = qs.add_parser("show")
    show.add_argument("id", type=int)

    review = s.add_parser("review")
    review.add_argument("id", type=int)
    review.add_argument("--agent", choices=["gpt", "muse"], required=True)
    review.add_argument(
        "--verdict",
        choices=["recommend", "approve_with_conditions", "reject", "needs_changes"],
        required=True,
    )
    review.add_argument("--notes", required=True)

    consensus = s.add_parser("consensus")
    consensus.add_argument("id", type=int)
    consensus.add_argument("--agent", choices=["gpt", "muse"], required=True)
    consensus.add_argument("--position", choices=["consensus", "no_consensus"], required=True)
    consensus.add_argument("--notes", required=True)

    submit = s.add_parser("submit")
    submit.add_argument("id", type=int)
    submit.add_argument("--actor", default="muse")
    submit.add_argument("--founder-impasse", action="store_true")
    submit.add_argument("--impasse-reason", default="")

    decision = s.add_parser("decide")
    decision.add_argument("id", type=int)
    decision.add_argument("--decision", choices=["approve", "reject"], required=True)
    decision.add_argument("--founder", required=True)
    decision.add_argument("--notes", required=True)

    start = s.add_parser("start")
    start.add_argument("id", type=int)
    start.add_argument("--actor", default="muse")

    complete = s.add_parser("complete")
    complete.add_argument("id", type=int)
    complete.add_argument("--summary", required=True)
    complete.add_argument("--failed", action="store_true")
    complete.add_argument("--actor", default="muse")

    finance = s.add_parser("finance")
    fs = finance.add_subparsers(dest="finance_sub", required=True)

    ap = fs.add_parser("authorize-provider")
    for name in ("provider", "service", "product", "purpose", "valid-from",
                 "founder", "approval-reference"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--mode", choices=["free", "paid"], required=True)
    ap.add_argument("--valid-until")
    ap.add_argument("--review-due")
    ap.add_argument("--conditions", default="")

    cp = fs.add_parser("check-provider")
    for name in ("provider", "service", "product"):
        cp.add_argument("--" + name, required=True)
    cp.add_argument("--purpose")
    cp.add_argument("--mode", choices=["free", "paid"])
    cp.add_argument("--on-date")

    rp = fs.add_parser("revoke-provider")
    rp.add_argument("id", type=int)
    rp.add_argument("--founder", required=True)
    rp.add_argument("--reason", required=True)

    ae = fs.add_parser("authorize-expense")
    ae.add_argument("--provider-auth-id", type=int, required=True)
    for name in ("purpose", "amount-limit", "currency", "billing-period",
                 "valid-from", "valid-until", "founder", "requester",
                 "expected-benefit", "payment-method-reference",
                 "approval-reference"):
        ae.add_argument("--" + name, required=True)

    re_ = fs.add_parser("revoke-expense")
    re_.add_argument("id", type=int)
    re_.add_argument("--founder", required=True)
    re_.add_argument("--reason", required=True)

    reserve = fs.add_parser("reserve")
    reserve.add_argument("--authorization-id", type=int, required=True)
    reserve.add_argument("--amount", required=True)
    reserve.add_argument("--currency", required=True)
    reserve.add_argument("--purpose", required=True)
    reserve.add_argument("--idempotency-key", required=True)
    reserve.add_argument("--on-date")
    reserve.add_argument("--expires-at")
    reserve.add_argument("--actor", default="orchestrator")

    settle = fs.add_parser("settle")
    settle.add_argument("id", type=int)
    settle.add_argument("--released", action="store_true")
    settle.add_argument("--actual-amount")
    settle.add_argument("--actor", default="orchestrator")
    settle.add_argument("--reason", default="")
    settle.add_argument("--on-date")

    fs.add_parser("blocks")

    audit = s.add_parser("audit")
    aa = audit.add_subparsers(dest="audit_sub", required=True)
    verify = aa.add_parser("verify")
    verify.add_argument("--anchor")
    verify.add_argument("--project-id")
    anchor = aa.add_parser("anchor")
    anchor.add_argument("--project-id")
    aa.add_parser("list")

    # Encaminha subcomandos da ponte sem duplicar a CLI central.
    bridge = s.add_parser("bridge", add_help=False)
    bridge.add_argument("bridge_args", nargs=argparse.REMAINDER)
    return p


def _print_row(row):
    print(json.dumps(dict(row), ensure_ascii=False, indent=2))


def main(argv=None):
    # A ponte é despachada antes do argparse central: com REMAINDER, o
    # argparse intercepta "--help" e opções do subcomando da ponte.
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw[:1] == ["bridge"]:
        from core.orchestrator.bridge_cli import main as bridge_main
        return bridge_main(raw[1:])
    args = parser().parse_args(argv)
    try:
        if args.cmd == "init":
            initialize()
            print(json.dumps(database_info(), ensure_ascii=False))
        elif args.cmd == "status":
            initialize()
            with connect(create=False) as c:
                tables = [
                    "proposals", "reviews", "provider_authorizations",
                    "expense_authorizations", "expense_ledger",
                    "financial_blocks", "audit_events", "consensus_records",
                ]
                counts = {
                    t: c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in tables
                }
            print(json.dumps(
                {"database": database_info(), "counts": counts},
                ensure_ascii=False, indent=2,
            ))
        elif args.cmd == "proposal":
            if args.sub == "create":
                pid = create_proposal(
                    args.title, args.objective, args.benefit, args.risk, args.cost,
                    args.created_by, args.scope, args.success_criteria, args.project_id,
                )
                print(f"Proposta criada: {pid}")
            elif args.sub == "revise":
                version = revise_proposal(
                    args.id, args.title, args.objective, args.benefit, args.risk,
                    args.cost, args.scope, args.success_criteria, args.project_id,
                    actor=args.actor,
                )
                print(f"Proposta {args.id} revisada para a versão {version}.")
            elif args.sub == "show":
                proposal, reviews = get_proposal(args.id)
                _print_row(proposal)
                print("Pareceres:")
                for review in reviews:
                    _print_row(review)
                print("Consenso:")
                for record in list_consensus(args.id):
                    _print_row(record)
            else:
                for proposal in list_proposals():
                    print(
                        f"#{proposal['id']} [{proposal['status']}] "
                        f"v{proposal['version']} {proposal['title']}"
                    )
        elif args.cmd == "review":
            add_review(args.id, args.agent, args.verdict, args.notes)
            print("Parecer append-only registrado.")
        elif args.cmd == "consensus":
            record_consensus(args.id, args.agent, args.position, args.notes)
            print("Posição de consenso registrada.")
        elif args.cmd == "submit":
            submit_for_decision(
                args.id, args.actor, founder_impasse=args.founder_impasse,
                impasse_reason=args.impasse_reason,
            )
            print("Impasse enviado ao fundador." if args.founder_impasse else "Enviado ao fundador.")
        elif args.cmd == "decide":
            decide(args.id, args.decision, args.founder, args.notes)
            print("Decisão registrada.")
        elif args.cmd == "start":
            start_execution(args.id, args.actor)
            print("Execução iniciada.")
        elif args.cmd == "complete":
            finish_execution(args.id, args.summary, not args.failed, args.actor)
            print("Resultado registrado.")
        elif args.cmd == "finance":
            if args.finance_sub == "authorize-provider":
                aid = authorize_provider(
                    args.provider, args.service, args.product, args.purpose,
                    args.mode, args.valid_from, args.valid_until, args.founder,
                    args.approval_reference, review_due=args.review_due,
                    conditions=args.conditions,
                )
                print(f"Autorização de provedor registrada: {aid}")
            elif args.finance_sub == "check-provider":
                row = check_provider_authorization(
                    args.provider, args.service, args.product,
                    purpose=args.purpose, mode=args.mode, on_date=args.on_date,
                )
                if row is None:
                    print("Sem autorização vigente para esse provedor/serviço/produto.")
                    raise SystemExit(2)
                _print_row(row)
            elif args.finance_sub == "revoke-provider":
                revoke_provider_authorization(args.id, args.founder, args.reason)
                print("Autorização de provedor revogada.")
            elif args.finance_sub == "authorize-expense":
                aid = authorize_expense(
                    args.provider_auth_id, args.purpose, args.amount_limit,
                    args.currency, args.billing_period, args.valid_from,
                    args.valid_until, args.founder, args.requester,
                    args.expected_benefit, args.payment_method_reference,
                    args.approval_reference,
                )
                print(f"Autorização de despesa registrada: {aid}")
            elif args.finance_sub == "revoke-expense":
                revoke_expense_authorization(args.id, args.founder, args.reason)
                print("Autorização de despesa revogada.")
            elif args.finance_sub == "reserve":
                rid = reserve_expense(
                    args.authorization_id, args.amount, args.currency, args.purpose,
                    args.idempotency_key, on_date=args.on_date, actor=args.actor,
                    expires_at=args.expires_at,
                )
                print(f"Reserva registrada: {rid}")
            elif args.finance_sub == "settle":
                settle_expense(
                    args.id, consumed=not args.released,
                    actual_amount=args.actual_amount, actor=args.actor,
                    reason=args.reason, on_date=args.on_date,
                )
                print("Reserva encerrada.")
            elif args.finance_sub == "blocks":
                for block in list_financial_blocks():
                    _print_row(block)
        elif args.cmd == "audit":
            if args.audit_sub == "verify":
                ok, msg = verify_chain(anchor_hash=args.anchor, project_id=args.project_id)
                print(msg)
                if not ok:
                    raise SystemExit(2)
            elif args.audit_sub == "anchor":
                print(json.dumps(export_anchor(project_id=args.project_id), indent=2))
            else:
                with connect(create=False) as c:
                    for row in c.execute("SELECT * FROM audit_events ORDER BY id"):
                        print(
                            f"#{row['id']} {row['created_at']} {row['event_type']} "
                            f"actor={row['actor']} "
                            f"entity={row['entity_type']}:{row['entity_id']} "
                            f"hash={row['event_hash'][:12]}"
                        )
    except (GovernanceError, sqlite3.Error, ValueError, FileNotFoundError,
            RuntimeError) as exc:
        print(f"BLOQUEADO/ERRO: {exc}", file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
