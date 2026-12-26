"""Opt-in integration tests. Use only a disposable PostgreSQL database."""
import os
import unittest

@unittest.skipUnless(os.getenv("CEREBRO_TEST_DATABASE_URL"),
                     "CEREBRO_TEST_DATABASE_URL não configurada; teste PostgreSQL ignorado.")
class PostgresIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["CEREBRO_BACKEND"] = "postgres"
        os.environ["CEREBRO_DATABASE_URL"] = os.environ["CEREBRO_TEST_DATABASE_URL"]
        from infrastructure.database.postgres_backend import initialize_postgres
        initialize_postgres()

    def test_authenticated_connection_and_schema(self):
        from infrastructure.database.postgres_backend import connect_postgres
        with connect_postgres(create=False) as conn:
            row = conn.execute("SELECT COUNT(*) AS n FROM proposals").fetchone()
            self.assertGreaterEqual(row["n"], 0)

if __name__ == "__main__":
    unittest.main()
