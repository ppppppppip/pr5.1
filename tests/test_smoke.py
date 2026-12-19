import unittest
from databridge.app import Application

class ImportTests(unittest.TestCase):
    def setUp(self):
        self.app = Application()

    def test_import(self):
        result = self.app.runner.run("J1", "station-a", ["A,10", "B,20"])
        self.assertEqual((result.status, result.imported), ("SUCCESS", 2))
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 2, "total": 30})

    def test_repeat(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        result = self.app.runner.run("J1", "station-a", ["A,10"])
        self.assertEqual(result.status, "SKIPPED")
        self.assertEqual(self.app.analytics.summary("station-a")["count"], 1)

    def test_separate_sources(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        self.app.runner.run("J2", "station-b", ["A,20"])
        self.assertEqual(self.app.analytics.summary("station-b")["total"], 20)

if __name__ == "__main__":
    unittest.main()
