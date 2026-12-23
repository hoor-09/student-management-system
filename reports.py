"""Application logic: class report and CSV export."""

import csv

import grades
import students


def class_report(conn):
    """Return one row per student with their average mark and result."""
    rows = []
    for s in students.list_students(conn):
        summary = grades.student_summary(conn, s["student_id"])
        rows.append(
            {
                "student_id": s["student_id"],
                "name": s["full_name"],
                "course": s["course"],
                "subjects": len(summary["grades"]),
                "average": summary["average"],
                "result": summary["result"],
            }
        )
    return rows


def report_totals(rows):
    """Return overall figures for a class report.

    Students without marks are left out of the averages.
    """
    graded = [r for r in rows if r["average"] is not None]
    passed = sum(1 for r in graded if r["result"] == "Pass")
    return {
        "students": len(rows),
        "graded": len(graded),
        "passed": passed,
        "failed": len(graded) - passed,
        "pass_rate": passed / len(graded) * 100 if graded else 0.0,
        "class_average": (
            sum(r["average"] for r in graded) / len(graded) if graded else None
        ),
        "highest": max(graded, key=lambda r: r["average"]) if graded else None,
        "lowest": min(graded, key=lambda r: r["average"]) if graded else None,
    }


def export_report_csv(rows, path):
    """Write the class report to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["student_id", "name", "course", "subjects", "average", "result"]
        )
        for r in rows:
            average = "" if r["average"] is None else f"{r['average']:.1f}"
            writer.writerow(
                [
                    r["student_id"],
                    r["name"],
                    r["course"],
                    r["subjects"],
                    average,
                    r["result"],
                ]
            )
