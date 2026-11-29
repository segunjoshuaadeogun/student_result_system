import csv
import os
import re
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, List, Optional, Sequence, Tuple

from results import MAX_SCORE, calculate_average, class_statistics, missing_subjects, ranked_results, result_summary, sorted_students
from student import SUBJECTS, Student


class ReportError(Exception):
    pass


def _table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    if not rows:
        return "No records to display."
    widths = []
    for index, header in enumerate(headers):
        widths.append(max([len(str(header))] + [len(str(row[index])) for row in rows]))
    separator = "-+-".join("-" * width for width in widths)

    def render(row: Sequence[Any]) -> str:
        return " | ".join(str(value).ljust(width) for value, width in zip(row, widths))

    return "\n".join([render(headers), separator] + [render(row) for row in rows])


def _score_text(entry: Any) -> str:
    if entry is None:
        return "N/A"
    raw_score = entry.get("value", 0) if isinstance(entry, Mapping) else entry
    try:
        return f"{float(raw_score):.2f}"
    except (TypeError, ValueError):
        return "N/A"


def _recorded_text(entry: Any) -> str:
    if not isinstance(entry, Mapping):
        return "N/A"
    return str(entry.get("recorded_at") or "N/A")


def _format_number(value: Any, suffix: str = "") -> str:
    if value is None:
        return "N/A"
    return f"{value:.2f}{suffix}"


def _student_label(student: Any) -> str:
    if student is None:
        return "N/A"
    return f"{student.full_name} ({student.student_id})"


def _report_directory(directory: Optional[Any]) -> Path:
    base = Path(directory) if directory else Path(__file__).resolve().parent / "reports"
    try:
        base.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ReportError(f"Could not create report directory: {exc}") from exc
    return base


def _safe_filename(filename: Any, default_prefix: str, extension: str) -> str:
    raw = "" if filename is None else str(filename).strip().replace("\\", "/")
    name = os.path.basename(raw)
    if not name:
        name = f"{default_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    if not name:
        name = default_prefix
    if not name.lower().endswith(extension.lower()):
        name += extension
    return name


def student_table(students: Iterable[Student]) -> str:
    rows = [
        (
            student.student_id,
            student.full_name,
            student.class_form,
            student.gender,
            student.date_of_birth,
            f"{len(student.scores)}/{len(SUBJECTS)}",
        )
        for student in students
    ]
    headers = ("Student ID", "Full Name", "Class/Form", "Gender", "Date of Birth", "Scores")
    return _table(headers, rows)


def build_student_report(student: Student) -> str:
    summary = result_summary(student)
    subject_rows = []
    for subject in SUBJECTS:
        entry = student.scores.get(subject)
        subject_rows.append((subject, _score_text(entry), _recorded_text(entry)))

    lines = [
        "STUDENT REPORT CARD",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"Student ID: {student.student_id}",
        f"Full Name: {student.full_name}",
        f"Class/Form: {student.class_form}",
        f"Gender: {student.gender}",
        f"Date of Birth: {student.date_of_birth}",
        "",
        "SUBJECT SCORES",
        _table(("Subject", "Score", "Recorded At"), subject_rows),
        "",
        f"Total: {summary['total']:.2f}/{summary['maximum_total']:.2f}",
        f"Average: {summary['average']:.2f}",
        f"Grade: {summary['grade']}",
        f"Status: {'Complete' if summary['complete'] else 'Incomplete'}",
    ]
    if summary["missing_subjects"]:
        lines.append(f"Missing Subjects: {', '.join(summary['missing_subjects'])}")
    return "\n".join(lines)


def build_results_report(students: Iterable[Student], sort_by: str = "average") -> str:
    student_list = list(students)
    rank_map = {
        summary["student"].student_id: summary["rank"]
        for summary in ranked_results(student_list)
    }
    ordered = sorted_students(student_list, sort_by)
    rows = []
    for student in ordered:
        summary = result_summary(student)
        rows.append(
            (
                rank_map.get(student.student_id, "-"),
                student.student_id,
                student.full_name,
                student.class_form,
                f"{summary['total']:.2f}",
                f"{summary['average']:.2f}",
                summary["grade"],
                "Complete" if summary["complete"] else "Incomplete",
            )
        )
    sort_key = (sort_by or "average").casefold()
    title = "STUDENT RESULTS" if sort_key.startswith("name") else "STUDENT RESULTS RANKED BY AVERAGE"
    return "\n".join(
        [
            title,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            _table(
                ("Rank", "Student ID", "Full Name", "Class/Form", "Total", "Average", "Grade", "Status"),
                rows,
            ),
        ]
    )


def build_statistics_report(students: Iterable[Student]) -> str:
    stats = class_statistics(students)
    return "\n".join(
        [
            "CLASS STATISTICS",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            f"Registered Students: {stats['student_count']}",
            f"Students With Complete Results: {stats['complete_count']}",
            f"Highest Total: {_format_number(stats['highest_total'])}/{MAX_SCORE * len(SUBJECTS):.0f}",
            f"Lowest Total: {_format_number(stats['lowest_total'])}/{MAX_SCORE * len(SUBJECTS):.0f}",
            f"Highest Average: {_format_number(stats['highest_average'])}",
            f"Lowest Average: {_format_number(stats['lowest_average'])}",
            f"Class Average: {_format_number(stats['class_average'])}",
            f"Top Student By Average: {_student_label(stats['highest_average_student'])}",
            f"Lowest Student By Average: {_student_label(stats['lowest_average_student'])}",
        ]
    )


def build_full_report(students: Iterable[Student]) -> str:
    student_list = list(students)
    parts = [build_results_report(student_list, "average"), build_statistics_report(student_list)]
    for student in sorted_students(student_list, "average"):
        parts.append(build_student_report(student))
    return "\n\n".join(parts)


def save_text_report(text: str, filename: Any = None, directory: Any = None) -> Path:
    target = _report_directory(directory) / _safe_filename(filename, "result_report", ".txt")
    try:
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(text)
    except OSError as exc:
        raise ReportError(f"Could not save text report: {exc}") from exc
    return target


def export_results_csv(students: Iterable[Student], filename: Any = None, directory: Any = None) -> Path:
    target = _report_directory(directory) / _safe_filename(filename, "results_export", ".csv")
    headers = ["Rank", "Student ID", "Full Name", "Class/Form", "Gender", "Date of Birth"]
    headers += list(SUBJECTS)
    headers += ["Total", "Average", "Grade", "Status", "Exported At"]

    try:
        with open(target, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(headers)
            exported_at = datetime.now().isoformat(timespec="seconds")
            for summary in ranked_results(students):
                student = summary["student"]
                row: List[Any] = [
                    summary["rank"],
                    student.student_id,
                    student.full_name,
                    student.class_form,
                    student.gender,
                    student.date_of_birth,
                ]
                for subject in SUBJECTS:
                    row.append(_score_text(student.scores.get(subject)))
                row.extend(
                    [
                        f"{summary['total']:.2f}",
                        f"{summary['average']:.2f}",
                        summary["grade"],
                        "Complete" if summary["complete"] else "Incomplete",
                        exported_at,
                    ]
                )
                writer.writerow(row)
    except OSError as exc:
        raise ReportError(f"Could not export CSV report: {exc}") from exc
    return target
