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

class DB02Idempotency(unittest.TestCase):
    """Ключ (источник, внешний id): повтор не увеличивает итог, смена значения — конфликт."""

    def setUp(self):
        self.app = Application()

    def test_same_record_in_other_job_not_double_counted(self):
        self.app.runner.run("J1", "s", ["A,10"])
        result = self.app.runner.run("J2", "s", ["A,10"])
        self.assertEqual(result.status, "SUCCESS")
        self.assertEqual(result.imported, 0)
        self.assertEqual(self.app.analytics.summary("s"), {"count": 1, "total": 10})

    def test_changed_value_is_conflict(self):
        self.app.runner.run("J1", "s", ["A,10"])
        result = self.app.runner.run("J2", "s", ["A,99"])
        self.assertEqual(result.status, "FAILED")
        self.assertEqual([e.line for e in result.errors], [1])
        self.assertIn("конфликт", result.errors[0].reason)
        self.assertEqual(self.app.analytics.summary("s"), {"count": 1, "total": 10})

    def test_duplicates_and_conflict_inside_one_file(self):
        result = self.app.runner.run("J1", "s", ["A,10", "A,10", "A,11"])
        self.assertEqual(result.status, "PARTIAL")
        self.assertEqual([e.line for e in result.errors], [3])
        self.assertEqual(self.app.analytics.summary("s"), {"count": 1, "total": 10})

    def test_same_id_in_different_sources_is_not_duplicate(self):
        self.app.runner.run("J1", "a", ["X,5"])
        self.app.runner.run("J2", "b", ["X,7"])
        self.assertEqual(self.app.analytics.summary("a")["total"], 5)
        self.assertEqual(self.app.analytics.summary("b")["total"], 7)

class DB03Retry(unittest.TestCase):
    """Повтор после ошибки с тем же job_id должен позволить завершить работу."""

    def setUp(self):
        self.app = Application()

    def test_retry_after_partial_completes(self):
        first = self.app.runner.run("J9", "s", ["A,1", "B,x"])
        self.assertEqual(first.status, "PARTIAL")
        second = self.app.runner.run("J9", "s", ["A,1", "B,2"])
        self.assertEqual(second.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("s"), {"count": 2, "total": 3})

    def test_retry_after_failed_completes(self):
        self.assertEqual(self.app.runner.run("J9", "s", ["x"]).status, "FAILED")
        self.assertEqual(self.app.runner.run("J9", "s", ["A,4"]).status, "SUCCESS")

    def test_completed_job_is_skipped(self):
        self.app.runner.run("J9", "s", ["A,1"])
        again = self.app.runner.run("J9", "s", ["A,1"])
        self.assertEqual(again.status, "SKIPPED")
        self.assertEqual(self.app.analytics.summary("s")["count"], 1)