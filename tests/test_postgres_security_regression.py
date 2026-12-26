"""Regressions adicionais para o gate PostgreSQL; somente DB cerebro_test_*."""
import os
import unittest

DSNS = {
    "founder": "CEREBRO_TEST_FOUNDER_DATABASE_URL",
    "gpt": "CEREBRO_TEST_GPT_DATABASE_URL",
    "muse": "CEREBRO_TEST_MUSE_DATABASE_URL",
    "finance": "CEREBRO_TEST_FINANCE_DATABASE_URL",
}
@unittest.skipUnless(all(os.getenv(v) for v in DSNS.values()),
                     "Quatro DSNs independentes do gate não configuradas.")
class PostgresSecurityRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import psycopg
        cls.psycopg = psycopg
        cls.dsn = {k: os.environ[v] for k, v in DSNS.items()}
        with psycopg.connect(cls.dsn["founder"]) as c:
            db = c.execute("SELECT current_database()").fetchone()[0]
            if not db.startswith("cerebro_test_"):
                raise RuntimeError("Testes recusados fora de cerebro_test_*")
            cls.project = "cerebro-hibrido"
            row = c.execute("""INSERT INTO cerebro_mvp.proposals
              (title,objective,benefit,risk,cost_estimate,scope,success_criteria,
               project_id,version,content_hash,status,created_by,created_at,updated_at)
              VALUES ('security-regression','o','b','r','0','s','ok',%s,1,%s,
               'awaiting_founder','Washington','2026-12-26T00:00:00.000Z',
               '2026-12-26T00:00:00.000Z') RETURNING id""",
              (cls.project, "c"*64)).fetchone()
            cls.proposal_id = row[0]

    def conn(self, role):
        c = self.psycopg.connect(self.dsn[role])
        c.execute("SET search_path TO cerebro_mvp, public")
        return c

    def test_founder_decision_fields_are_immutable_after_decision(self):
        with self.conn("founder") as c:
            c.execute("""UPDATE proposals SET status='approved',
                decision_by='Washington', decision_at='2026-12-26T00:00:00.000Z',
                decision_notes='approved in disposable test' WHERE id=%s""",
                (self.proposal_id,))
        with self.conn("founder") as c:
            with self.assertRaises(Exception):
                c.execute("UPDATE proposals SET decision_notes='rewritten' WHERE id=%s",
                          (self.proposal_id,))
            c.rollback()
        with self.conn("founder") as c:
            with self.assertRaises(Exception):
                c.execute("UPDATE proposals SET decision_by=NULL WHERE id=%s",
                          (self.proposal_id,))
            c.rollback()

    def test_gpt_cannot_write_project_without_access(self):
        with self.conn("gpt") as c:
            with self.assertRaises(Exception):
                c.execute("""INSERT INTO proposals
                    (title,objective,benefit,risk,cost_estimate,scope,success_criteria,
                     project_id,version,content_hash,status,created_by,created_at,updated_at)
                    VALUES ('cross','o','b','r','0','s','ok','project-muse',1,%s,
                    'draft','gpt','2026-12-26T00:00:00.000Z','2026-12-26T00:00:00.000Z')""",
                    ("d"*64,))
            c.rollback()

    def test_finance_cannot_read_proposals(self):
        with self.conn("finance") as c:
            with self.assertRaises(Exception):
                c.execute("SELECT * FROM proposals")
            c.rollback()

    def test_each_login_maps_to_expected_principal(self):
        expected = {"founder": ("Washington","founder"), "gpt": ("gpt","gpt"),
                    "muse": ("muse","muse"), "finance": ("finance","finance")}
        for who, pair in expected.items():
            with self.conn(who) as c:
                actual = c.execute("""SELECT cerebro_mvp.app_principal_id(),
                    cerebro_mvp.app_principal_role()""").fetchone()
                self.assertEqual(tuple(actual), pair)

if __name__ == "__main__":
    unittest.main()
