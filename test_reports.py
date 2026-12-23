"""Unit tests for reports. Run all tests with: python3 -m unittest -v"""

import csv
import os
import tempfile
import unittest

import database
import reports
import seed_data


class TestReports(unittest.TestCase):
    def setUp(self):
        self.conn = database.connect(":memory:")
        database.init_db(self.conn)
        seed_data.seed_demo_data(self.conn)
        self.rows = reports.class_report(self.conn)

    def test_report_has_one_row_per_student(self):
        self.assertEqual(len(self.rows), 6)

    def test_results_use_the_pass_mark(self):
        by_name = {r["name"]: r for r in self.rows}
        self.assertEqual(by_name["Aisha Khan"]["result"], "Pass")
        self.assertEqual(
            by_name["Omar Hassan"]["result"], "Fail"
        )  # average 48.3

    def test_totals(self):
        totals = reports.report_totals(self.rows)
        self.assertEqual(totals["passed"], 4)
        self.assertEqual(totals["failed"], 2)
        self.assertAlmostEqual(totals["pass_rate"], 66.7, places=1)
        self.assertEqual(totals["highest"]["name"], "Layla Ahmed")
        self.assertEqual(totals["lowest"]["name"], "Mariam Saleh")

    def test_csv_export(self):
        path = os.path.join(tempfile.mkdtemp(), "report.csv")
        reports.export_report_csv(self.rows, path)
        with open(path, newline="", encoding="utf-8") as file:
            lines = list(csv.reader(file))
        self.assertEqual(
            lines[0],
            ["student_id", "name", "course", "subjects", "average", "result"],
        )
        self.assertEqual(len(lines), 7)  # header + 6 students


if __name__ == "__main__":
    unittest.main()
