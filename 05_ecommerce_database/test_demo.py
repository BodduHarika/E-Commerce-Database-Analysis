"""Smoke tests for supplied generated data and SQL queries."""
import unittest, sqlite3, json, pathlib, csv
ROOT=pathlib.Path(__file__).resolve().parent
class DemoTest(unittest.TestCase):
    def test_csv_and_sqlite_match(self):
        with (ROOT/"outputs"/"data.csv").open() as f: n=sum(1 for _ in csv.DictReader(f))
        self.assertGreater(n,0)
        with sqlite3.connect(ROOT/"outputs"/"data.sqlite") as c:
            self.assertEqual(n,c.execute("SELECT COUNT(*) FROM records").fetchone()[0])
    def test_queries(self):
        with sqlite3.connect(ROOT/"outputs"/"data.sqlite") as c:
            for q in (ROOT/"sql"/"queries.sql").read_text().split(";"):
                if q.strip() and "SELECT" in q.upper(): c.execute(q).fetchall()
    def test_metrics_and_dashboard(self):
        self.assertTrue(json.loads((ROOT/"outputs"/"metrics.json").read_text()))
        self.assertIn("SYNTHETIC DEMO DATA",(ROOT/"outputs"/"dashboard.html").read_text())
        self.assertTrue((ROOT/"outputs"/"chart_1.png").stat().st_size>1000)
if __name__=="__main__": unittest.main(verbosity=2)
