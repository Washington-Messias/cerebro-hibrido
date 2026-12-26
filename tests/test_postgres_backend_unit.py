import unittest
from infrastructure.database.postgres_backend import HybridRow, translate_sql

class PostgresAdapterUnitTests(unittest.TestCase):
    def test_qmark_and_lastrowid_translation(self):
        sql, wants_id = translate_sql("INSERT INTO proposals(title) VALUES(?)")
        self.assertIn("VALUES(%s)", sql)
        self.assertTrue(sql.endswith("RETURNING id"))
        self.assertTrue(wants_id)

    def test_no_returning_added_to_composite_key_table(self):
        sql, wants_id = translate_sql("INSERT INTO proposal_versions VALUES(?,?,?,?,?,?)")
        self.assertNotIn("RETURNING", sql)
        self.assertFalse(wants_id)

    def test_existing_returning_is_preserved(self):
        sql, wants_id = translate_sql("INSERT INTO proposals(title) VALUES(?) RETURNING id")
        self.assertEqual(sql.count("RETURNING"), 1)
        self.assertFalse(wants_id)

    def test_sqlite_time_function_is_translated(self):
        sql, _ = translate_sql("SELECT strftime('%Y-%m-%dT%H:%M:%fZ','now')")
        self.assertIn("clock_timestamp()", sql)

    def test_hybrid_row_supports_name_and_index(self):
        row = HybridRow({"id": 7, "name": "muse"})
        self.assertEqual(row["id"], 7)
        self.assertEqual(row[0], 7)
        self.assertEqual(row[1], "muse")

if __name__ == "__main__":
    unittest.main()
