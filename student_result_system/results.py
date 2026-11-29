from collections.abc import Mapping
from typing import Any, Dict, Iterable, List, Optional, Tuple

from student import SUBJECTS, Student

MAX_SCORE = 100.0
GRADE_THRESHOLDS = (
    (80.0, "A"),
    (70.0, "B"),
    (60.0, "C"),
    (50.0, "D"),
    (0.0, "F"),
)


def score_value(student: Student, subject: str) -> float:
    entry = student.scores.get(subject)
    if entry is None:
        return 0.0
    raw_score = entry.get("value", 0) if isinstance(entry, Mapping) else entry
    try:
        return float(raw_score)
    except (TypeError, ValueError):
        return 0.0


def missing_subjects(student: Student) -> Tuple[str, ...]:
    return tuple(subject for subject in SUBJECTS if subject not in student.scores)


def calculate_total(student: Student) -> float:
    return round(sum(score_value(student, subject) for subject in SUBJECTS), 2)


def calculate_average(student: Student) -> float:
    return round(calculate_total(student) / len(SUBJECTS), 2)


def assign_grade(average: Any) -> str:
    try:
        value = float(average)
    except (TypeError, ValueError):
        value = 0.0
    for minimum, grade in GRADE_THRESHOLDS:
        if value >= minimum:
            return grade
    return "F"


def result_summary(student: Student) -> Dict[str, Any]:
    total = calculate_total(student)
    average = calculate_average(student)
    missing = missing_subjects(student)
    return {
        "student": student,
        "total": total,
        "average": average,
        "grade": assign_grade(average),
        "complete": not missing,
        "missing_subjects": missing,
        "maximum_total": round(MAX_SCORE * len(SUBJECTS), 2),
    }


def sorted_students(students: Iterable[Student], sort_by: str = "average") -> List[Student]:
    student_list = list(students)
    key = "" if sort_by is None else str(sort_by).strip().casefold()
    if key in ("name", "names", "full_name"):
        return sorted(
            student_list,
            key=lambda student: (student.full_name.casefold(), student.student_id.casefold()),
        )
    if key in ("id", "student_id"):
        return sorted(student_list, key=lambda student: student.student_id.casefold())
    if key in ("total", "total_score"):
        return sorted(
            student_list,
            key=lambda student: (
                -calculate_total(student),
                student.full_name.casefold(),
                student.student_id.casefold(),
            ),
        )
    return sorted(
        student_list,
        key=lambda student: (
            -calculate_average(student),
            student.full_name.casefold(),
            student.student_id.casefold(),
        ),
    )


def ranked_results(students: Iterable[Student]) -> List[Dict[str, Any]]:
    ranked: List[Dict[str, Any]] = []
    previous_average: Optional[float] = None
    previous_rank = 0
    for position, student in enumerate(sorted_students(students, "average"), start=1):
        average = calculate_average(student)
        if previous_average is not None and average == previous_average:
            rank = previous_rank
        else:
            rank = position
            previous_rank = position
            previous_average = average
        summary = result_summary(student)
        summary["rank"] = rank
        ranked.append(summary)
    return ranked


def class_statistics(students: Iterable[Student]) -> Dict[str, Any]:
    student_list = list(students)
    complete_students = [student for student in student_list if not missing_subjects(student)]
    statistics: Dict[str, Any] = {
        "student_count": len(student_list),
        "complete_count": len(complete_students),
        "highest_total": None,
        "lowest_total": None,
        "highest_average": None,
        "lowest_average": None,
        "class_average": None,
        "highest_total_student": None,
        "lowest_total_student": None,
        "highest_average_student": None,
        "lowest_average_student": None,
    }
    if not complete_students:
        return statistics

    totals = [calculate_total(student) for student in complete_students]
    averages = [calculate_average(student) for student in complete_students]
    statistics.update(
        {
            "highest_total": max(totals),
            "lowest_total": min(totals),
            "highest_average": max(averages),
            "lowest_average": min(averages),
            "class_average": round(sum(averages) / len(averages), 2),
            "highest_total_student": max(complete_students, key=calculate_total),
            "lowest_total_student": min(complete_students, key=calculate_total),
            "highest_average_student": max(complete_students, key=calculate_average),
            "lowest_average_student": min(complete_students, key=calculate_average),
        }
    )
    return statistics
