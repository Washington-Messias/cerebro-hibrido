import tempfile
import unittest
from pathlib import Path

from core.governance.governance import *
from infrastructure.audit.audit import export_anchor, verify_chain
from infrastructure.database.database import connect, initialize


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        initialize(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def consensus(self, pid):
        record_consensus(pid, "gpt", "consensus", "concordo", self.db)
        record_consensus(pid, "muse", "consensus", "viável", self.db)

    def proposal(self):
        return create_proposal(
            "t", "o", "b", "r", "zero", "founder", "scope", "criteria", "core", self.db
        )

    def paid_authorizations(self, limit="5.00", purpose="inference"):
        pa = authorize_provider(
            "Vendor", "API", "Model-X", purpose, "paid",
            "2026-01-01", "2027-12-31", "founder", "APR-1", self.db,
        )
        ea = authorize_expense(
            pa, purpose, limit, "BRL", "monthly", "2026-01-01", "2027-12-31",
            "founder", "team", "benefit", "wallet-ref", "APR-2", self.db,
        )
        return pa, ea

    def test_cannot_resubmit_completed_or_rejected(self):
        p = self.proposal()
        add_review(p, "muse", "recommend", "ok", self.db)
        add_review(p, "gpt", "recommend", "ok", self.db)
        self.consensus(p)
        submit_for_decision(p, path=self.db)
        decide(p, "reject", "founder", "no", self.db)
        with self.assertRaises(GovernanceError):
            submit_for_decision(p, path=self.db)

    def test_completed_is_terminal(self):
        p = self.proposal()
        add_review(p, "muse", "recommend", "ok", self.db)
        add_review(p, "gpt", "recommend", "ok", self.db)
        self.consensus(p)
        submit_for_decision(p, path=self.db)
        decide(p, "approve", "founder", "ok", self.db)
        start_execution(p, path=self.db)
        finish_execution(p, "done", path=self.db)
        for action in (
            lambda: submit_for_decision(p, path=self.db),
            lambda: start_execution(p, path=self.db),
            lambda: finish_execution(p, "again", path=self.db),
        ):
            with self.assertRaises(GovernanceError):
                action()

    def test_review_is_append_only(self):
        p = self.proposal()
        add_review(p, "muse", "recommend", "first", self.db)
        add_review(p, "muse", "approve_with_conditions", "second", self.db)
        with connect(self.db) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM reviews").fetchone()[0], 2)

    def test_needs_changes_requires_new_version(self):
        p = self.proposal()
        add_review(p, "muse", "recommend", "ok", self.db)
        add_review(p, "gpt", "needs_changes", "corrige", self.db)
        with self.assertRaises(GovernanceError):
            add_review(p, "gpt", "recommend", "sem mudar", self.db)
        version = revise_proposal(
            p, "t2", "o", "b", "r", "zero", "scope2", "criteria", "core",
            actor="muse", path=self.db,
        )
        self.assertEqual(version, 2)
        with self.assertRaises(GovernanceError):
            submit_for_decision(p, path=self.db)  # pareceres da v1 não valem
        add_review(p, "muse", "recommend", "ok v2", self.db)
        add_review(p, "gpt", "recommend", "ok v2", self.db)
        self.consensus(p)
        submit_for_decision(p, path=self.db)

    def test_money_rejects_nan_inf_and_huge(self):
        for value in ("NaN", "Infinity", "-Infinity", "0", "-1", "1e1000", "1.234"):
            with self.assertRaises(GovernanceError):
                parse_cents(value)

    def test_cumulative_limit_and_idempotency(self):
        _, ea = self.paid_authorizations()
        reserve_expense(ea, "3.00", "BRL", "inference", "key-1", "2026-12-24", self.db)
        with self.assertRaises(GovernanceError):
            reserve_expense(ea, "3.00", "BRL", "inference", "key-2", "2026-12-24", self.db)
        self.assertEqual(
            reserve_expense(ea, "3.00", "BRL", "inference", "key-1", "2026-12-24", self.db),
            1,
        )
        self.assertEqual(
            reserve_expense(ea, "5.00", "BRL", "inference", "key-3", "2027-01-01", self.db),
            2,
        )

    def test_currency_and_purpose_must_match(self):
        _, ea = self.paid_authorizations()
        with self.assertRaises(GovernanceError):
            reserve_expense(ea, "1", "USD", "inference", "k", "2026-12-24", self.db)

    def test_expense_purpose_must_match_provider(self):
        pa = authorize_provider(
            "Vendor", "API", "Model-X", "finalidade A", "paid",
            "2026-01-01", "2027-12-31", "founder", "APR-1", self.db,
        )
        with self.assertRaises(GovernanceError):
            authorize_expense(
                pa, "finalidade B", "5", "BRL", "monthly", "2026-01-01",
                "2027-12-31", "founder", "team", "benefit", "wallet", "APR-2", self.db,
            )

    def test_revoked_provider_blocks_reserve_and_records_block(self):
        pa, ea = self.paid_authorizations()
        revoke_provider_authorization(pa, "founder", "teste", self.db)
        with self.assertRaises(GovernanceError):
            reserve_expense(ea, "1", "BRL", "inference", "k-revoked", "2026-12-24", self.db)
        blocks = list_financial_blocks(self.db)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["notified_to"], "bob")
        self.assertEqual(blocks[0]["notification_status"], "pending_local")
        self.assertIn("provedor", blocks[0]["reason"])

    def test_free_provider_permanent_with_review(self):
        aid = authorize_provider(
            "Google", "Gemini API", "modelo gratuito", "testes", "free",
            "2026-12-24", None, "founder", "APR-FREE", self.db,
            review_due="2027-06-24", conditions="cota gratuita conhecida",
        )
        row = check_provider_authorization(
            "Google", "Gemini API", "modelo gratuito",
            purpose="testes", mode="free", on_date="2027-06-24", path=self.db,
        )
        self.assertIsNotNone(row)
        self.assertEqual(row["id"], aid)
        # Depois da data de revisão, o uso fica suspenso até nova revisão.
        self.assertIsNone(check_provider_authorization(
            "Google", "Gemini API", "modelo gratuito",
            purpose="testes", mode="free", on_date="2027-06-25", path=self.db,
        ))
        with self.assertRaises(GovernanceError):
            authorize_provider(
                "X", "Y", "Z", "testes", "free", "2026-12-24", None,
                "founder", "APR-X", self.db,
            )  # permanente sem revisão periódica

    def test_paid_provider_requires_valid_until(self):
        with self.assertRaises(GovernanceError):
            authorize_provider(
                "Vendor", "API", "Model", "inference", "paid",
                "2026-01-01", None, "founder", "APR-P", self.db,
            )

    def test_released_key_cannot_be_reused_silently(self):
        _, ea = self.paid_authorizations()
        rid = reserve_expense(ea, "5", "BRL", "inference", "key-r", "2026-12-24", self.db)
        settle_expense(rid, consumed=False, path=self.db, actor="bob", reason="cancelado")
        with self.assertRaises(GovernanceError):
            reserve_expense(ea, "5", "BRL", "inference", "key-r", "2026-12-24", self.db)
        self.assertIsNotNone(
            reserve_expense(ea, "5", "BRL", "inference", "key-r2", "2026-12-24", self.db)
        )

    def test_stale_reservation_expires_and_actual_amount_counts(self):
        _, ea = self.paid_authorizations()
        rid = reserve_expense(
            ea, "5", "BRL", "inference", "key-stale", "2026-12-24", self.db,
            expires_at="2026-12-25",
        )
        # Depois do vencimento, a reserva parada libera o teto.
        reserve_expense(ea, "5", "BRL", "inference", "key-new", "2026-12-26", self.db)
        with connect(self.db) as c:
            state = c.execute(
                "SELECT state FROM expense_ledger WHERE id=?", (rid,)
            ).fetchone()[0]
        self.assertEqual(state, "released")

    def test_settle_with_actual_amount_frees_difference(self):
        _, ea = self.paid_authorizations()
        rid = reserve_expense(ea, "5", "BRL", "inference", "key-a", "2026-12-24", self.db)
        settle_expense(
            rid, consumed=True, path=self.db, actual_amount="2.50",
            actor="bob", reason="consumo real",
        )
        self.assertIsNotNone(
            reserve_expense(ea, "2.50", "BRL", "inference", "key-b", "2026-12-24", self.db)
        )

    def test_audit_atomic_with_state_change(self):
        p = self.proposal()
        with connect(self.db) as c:
            c.execute("DROP TABLE audit_events")
        with self.assertRaises(Exception):
            add_review(p, "muse", "recommend", "x", self.db)
        with connect(self.db) as c:
            self.assertEqual(
                c.execute("SELECT status FROM proposals").fetchone()[0], "draft"
            )

    def test_anchor_detects_tail_truncation(self):
        self.proposal()
        anchor = export_anchor(self.db)["last_event_hash"]
        with connect(self.db) as c:
            c.execute("DELETE FROM audit_events")
        ok, _ = verify_chain(self.db, anchor_hash=anchor)
        self.assertFalse(ok)

    def test_bad_date_is_governance_error(self):
        with self.assertRaises(GovernanceError):
            authorize_provider(
                "V", "S", "P", "purpose", "free", "not-date", "2027-01-01",
                "founder", "APR", self.db,
            )

    def test_missing_database_does_not_create_file(self):
        missing = Path(self.tmp.name) / "missing.db"
        with self.assertRaises(FileNotFoundError):
            verify_chain(missing)
        self.assertFalse(missing.exists())

    def test_unsupported_currency_is_rejected(self):
        pa, _ = self.paid_authorizations()
        for currency in ("XXX", "ZZZ", "BR", "BRLX"):
            with self.assertRaises(GovernanceError):
                authorize_expense(
                    pa, "inference", "5", currency, "monthly", "2026-01-01",
                    "2027-12-31", "founder", "team", "benefit", "wallet",
                    "APR-CUR", self.db,
                )

    def test_expired_reservation_cannot_settle_as_consumed(self):
        _, ea = self.paid_authorizations()
        rid = reserve_expense(
            ea, "5", "BRL", "inference", "key-expire-settle", "2026-12-24",
            self.db, expires_at="2026-12-25",
        )
        with self.assertRaises(GovernanceError):
            settle_expense(
                rid, consumed=True, path=self.db, actual_amount="5",
                actor="bob", reason="tarde", on_date="2026-12-26",
            )
        with connect(self.db) as c:
            row = c.execute(
                "SELECT state, actual_amount_cents FROM expense_ledger WHERE id=?",
                (rid,),
            ).fetchone()
        self.assertEqual(row["state"], "released")
        self.assertEqual(row["actual_amount_cents"], 0)

    def test_migration_creates_backup_and_sets_version(self):
        legacy = Path(self.tmp.name) / "legacy.db"
        initialize(legacy)
        with connect(legacy) as c:
            c.execute("ALTER TABLE financial_blocks DROP COLUMN notification_status")
            c.execute("PRAGMA user_version=0")
        initialize(legacy)
        backups = list(Path(self.tmp.name).glob("legacy.db.backup-*"))
        self.assertEqual(len(backups), 1)
        with connect(legacy) as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 2)
            cols = {r[1] for r in c.execute("PRAGMA table_info(financial_blocks)")}
        self.assertIn("notification_status", cols)

    def test_submit_requires_explicit_consensus_from_both(self):
        p = self.proposal()
        add_review(p, "gpt", "recommend", "proposta", self.db)
        add_review(p, "muse", "recommend", "viável", self.db)
        with self.assertRaises(GovernanceError):
            submit_for_decision(p, path=self.db)
        record_consensus(p, "gpt", "consensus", "concordo", self.db)
        with self.assertRaises(GovernanceError):
            submit_for_decision(p, path=self.db)
        record_consensus(p, "muse", "consensus", "concordo", self.db)
        submit_for_decision(p, path=self.db)

    def test_no_consensus_goes_to_founder_as_impasse(self):
        p = self.proposal()
        add_review(p, "gpt", "recommend", "proposta", self.db)
        add_review(p, "muse", "approve_with_conditions", "risco", self.db)
        record_consensus(p, "gpt", "consensus", "manter", self.db)
        record_consensus(p, "muse", "no_consensus", "divergência", self.db)
        with self.assertRaises(GovernanceError):
            submit_for_decision(p, path=self.db)
        submit_for_decision(
            p, path=self.db, founder_impasse=True,
            impasse_reason="divergência técnica não resolvida",
        )
        decide(p, "approve", "founder", "decisão expressa do fundador", self.db)

    def test_consensus_is_append_only_and_version_bound(self):
        p = self.proposal()
        add_review(p, "gpt", "needs_changes", "corrige", self.db)
        add_review(p, "muse", "recommend", "ok", self.db)
        with self.assertRaises(GovernanceError):
            record_consensus(p, "gpt", "consensus", "cedo demais", self.db)
        record_consensus(p, "muse", "no_consensus", "aguardar correção", self.db)
        revise_proposal(
            p, "t2", "o", "b", "r", "zero", "scope2", "criteria", "core",
            actor="gpt", path=self.db,
        )
        add_review(p, "gpt", "recommend", "ok v2", self.db)
        add_review(p, "muse", "recommend", "ok v2", self.db)
        with self.assertRaises(GovernanceError):
            submit_for_decision(p, path=self.db)  # consenso da v1 não vale
        self.consensus(p)
        submit_for_decision(p, path=self.db)
        self.assertEqual(len(list_consensus(p, self.db)), 3)

    def test_new_review_invalidates_previous_consensus(self):
        for agent in ("gpt", "muse"):
            p = self.proposal()
            add_review(p, "gpt", "recommend", "ok", self.db)
            add_review(p, "muse", "recommend", "ok", self.db)
            self.consensus(p)
            add_review(p, agent, "recommend", "novo parecer", self.db)
            with self.assertRaises(GovernanceError):
                submit_for_decision(p, path=self.db)
            record_consensus(p, "gpt", "consensus", "renovado", self.db)
            with self.assertRaises(GovernanceError):
                submit_for_decision(p, path=self.db)
            record_consensus(p, "muse", "consensus", "renovado", self.db)
            submit_for_decision(p, path=self.db)
            self.assertEqual(len(list_consensus(p, self.db)), 4)

if __name__ == "__main__":
    unittest.main()
