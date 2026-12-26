"""Gate PostgreSQL descartável: RLS, spoofing, decisão, concorrência e auditoria."""
import os, threading, unittest
VARS=("CEREBRO_TEST_FOUNDER_DATABASE_URL","CEREBRO_TEST_GPT_DATABASE_URL","CEREBRO_TEST_MUSE_DATABASE_URL","CEREBRO_TEST_FINANCE_DATABASE_URL")
@unittest.skipUnless(all(os.getenv(v) for v in VARS),"DSNs do gate PostgreSQL não configuradas")
class PostgresGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import psycopg
        cls.psycopg=psycopg
        cls.dsn=dict(zip(("founder","gpt","muse","finance"),(os.environ[v] for v in VARS)))
        for dsn in cls.dsn.values():
            with psycopg.connect(dsn) as c:
                db=c.execute("SELECT current_database()").fetchone()[0]
                assert db.startswith("cerebro_test"),db
        with psycopg.connect(cls.dsn["founder"]) as c:
            c.execute("SET search_path TO cerebro_mvp,public")
            cls.ids={}
            for project in ("project-gpt","project-muse"):
                row=c.execute("""INSERT INTO proposals(title,objective,benefit,risk,cost_estimate,scope,success_criteria,project_id,content_hash,status,created_by,created_at,updated_at)
                VALUES('gate','o','b','r','0','s','ok',%s,%s,'awaiting_founder','Washington','2026-01-01T00:00:00.000Z','2026-01-01T00:00:00.000Z') RETURNING id""",(project,"a"*64)).fetchone()
                cls.ids[project]=row[0]
            c.commit()
    def conn(self,who):
        c=self.psycopg.connect(self.dsn[who]);c.execute("SET search_path TO cerebro_mvp,public");return c
    def test_rls_read_isolation(self):
        with self.conn("gpt") as c:
            rows=c.execute("SELECT project_id FROM proposals WHERE id IN (%s,%s)",tuple(self.ids.values())).fetchall()
            self.assertEqual([r[0] for r in rows],["project-gpt"])
        with self.conn("muse") as c:
            rows=c.execute("SELECT project_id FROM proposals WHERE id IN (%s,%s)",tuple(self.ids.values())).fetchall()
            self.assertEqual([r[0] for r in rows],["project-muse"])
    def test_spoofing_blocked(self):
        for who,agent,project in (("gpt","muse","project-gpt"),("muse","gpt","project-muse")):
            with self.conn(who) as c:
                with self.assertRaises(Exception):
                    c.execute("INSERT INTO reviews(proposal_id,proposal_version,proposal_hash,round,agent,verdict,notes,created_at) VALUES(%s,1,%s,1,%s,'recommend','x','2026-01-01T00:00:00.000Z')",(self.ids[project],"a"*64,agent))
                c.rollback()
    def test_founder_decision_only(self):
        pid=self.ids["project-gpt"]
        with self.conn("gpt") as c:
            with self.assertRaises(Exception):
                c.execute("UPDATE proposals SET status='approved',decision_by='Washington' WHERE id=%s",(pid,))
            c.rollback()
        with self.conn("founder") as c:
            c.execute("UPDATE proposals SET status='approved',decision_by='Washington',decision_at='2026-01-01T00:00:00.000Z' WHERE id=%s",(pid,));c.commit()
    def test_audit_concurrency_and_tamper_block(self):
        os.environ["CEREBRO_BACKEND"]="postgres";os.environ["CEREBRO_DATABASE_URL"]=self.dsn["gpt"]
        from infrastructure.database.postgres_backend import transaction_postgres
        from infrastructure.audit.audit import append_event,verify_chain
        errors=[]
        def worker(n):
            try:
                conn=transaction_postgres()
                try:
                    append_event(conn,"gate.concurrent","gpt","proposal",self.ids["project-gpt"],{"n":n});conn.commit()
                finally:conn.close()
            except Exception as e:errors.append(e)
        threads=[threading.Thread(target=worker,args=(i,)) for i in range(8)]
        [t.start() for t in threads];[t.join() for t in threads]
        self.assertEqual(errors,[])
        ok,msg=verify_chain(project_id="project-gpt");self.assertTrue(ok,msg)
        with self.conn("gpt") as c:
            with self.assertRaises(Exception):
                c.execute("UPDATE audit_events SET event_hash=%s WHERE project_id='project-gpt'",("b"*64,))
            c.rollback()
if __name__=="__main__":unittest.main()
