import unittest
from pathlib import Path
from databridge.app import Application

SHIFT = Path(__file__).resolve().parent.parent / "data" / "shift.csv"


class DB01RowErrors(unittest.TestCase):
    """DB-01: невалидные строки не должны теряться молча."""

    def setUp(self):
        self.app = Application()

    def test_shift_csv_partial_with_line_and_reason(self):
        lines = SHIFT.read_text().splitlines()
        result = self.app.runner.run("J17", "station-a", lines)
        self.assertEqual(result.status, "PARTIAL")
        self.assertEqual(result.imported, 2)
        self.assertEqual([e.line for e in result.errors], [2])
        self.assertIn("20x", result.errors[0].reason)
        self.assertEqual(self.app.analytics.summary("station-a"),
                         {"count": 2, "total": 40})

    def test_all_defect_kinds_reported(self):
        lines = ["A,1,2", "A,-5", ",7", "A", "A,x"]
        result = self.app.runner.run("J1", "s", lines)
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.imported, 0)
        self.assertEqual([e.line for e in result.errors], [1, 2, 3, 4, 5])

    def test_clean_file_is_success_without_errors(self):
        result = self.app.runner.run("J1", "s", ["A,0", "B,5"])
        self.assertEqual((result.status, result.imported, len(result.errors)),
                         ("SUCCESS", 2, 0))