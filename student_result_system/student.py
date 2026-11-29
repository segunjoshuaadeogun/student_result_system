import re
from collections.abc import Mapping
from datetime import datetime
from typing import Any, Dict, Optional, Tuple

SUBJECTS = (
    "Mathematics",
    "English Language",
    "Physics",
    "Chemistry",
    "Biology",
)

GENDER_LABELS = {
    "M": "Male",
    "MALE": "Male",
    "F": "Female",
    "FEMALE": "Female",
    "O": "Other",
    "OTHER": "Other",
}

STUDENT_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9/\-]{2,19}$")
DATE_OF_BIRTH_FORMAT = "%Y-%m-%d"


class StudentError(ValueError):
    pass


def validate_student_id(student_id: Any) -> str:
    raw = "" if student_id is None else str(student_id)
    value = raw.strip().upper()
    if not STUDENT_ID_PATTERN.fullmatch(value):
        raise StudentError("Student ID must be 3-20 characters and may contain letters, numbers, '/' or '-'.")
    return value


def validate_name(value: Any, label: str = "Name") -> str:
    raw = "" if value is None else str(value)
    text = " ".join(raw.strip().split())
    if not text:
        raise StudentError(f"{label} is required.")
    if len(text) > 100:
        raise StudentError(f"{label} must not exceed 100 characters.")
    return text


def validate_class_form(value: Any) -> str:
    return validate_name(value, "Class/Form")


def validate_gender(value: Any) -> str:
    raw = "" if value is None else str(value)
    key = raw.strip().upper()
    if key not in GENDER_LABELS:
        raise StudentError("Gender must be Male, Female, or Other.")
    return GENDER_LABELS[key]


def validate_date_of_birth(value: Any) -> str:
    raw = "" if value is None else str(value)
    try:
        date_of_birth = datetime.strptime(raw.strip(), DATE_OF_BIRTH_FORMAT).date()
    except ValueError as exc:
        raise StudentError("Date of birth must be in YYYY-MM-DD format.") from exc
    if date_of_birth > datetime.now().date():
        raise StudentError("Date of birth cannot be in the future.")
    return date_of_birth.isoformat()


def validate_score(value: Any) -> float:
    if value is None or isinstance(value, bool):
        raise StudentError("Score must be a number between 0 and 100.")
    try:
        score = float(value)
    except (TypeError, ValueError) as exc:
        raise StudentError("Score must be a number between 0 and 100.") from exc
    if not 0 <= score <= 100:
        raise StudentError("Score must be between 0 and 100.")
    return round(score, 2)


def parse_timestamp(value: Any) -> str:
    raw = "" if value is None else str(value).strip()
    if not raw:
        return datetime.now().isoformat(timespec="seconds")
    try:
        datetime.fromisoformat(raw)
    except ValueError as exc:
        raise StudentError("Recorded date must be a valid ISO date/time.") from exc
    return raw


def normalise_score_entry(entry: Any) -> Dict[str, Any]:
    if isinstance(entry, Mapping):
        raw_score = entry.get("value", entry.get("score"))
        raw_timestamp = entry.get("recorded_at", entry.get("date_recorded"))
    else:
        raw_score = entry
        raw_timestamp = None
    return {
        "value": validate_score(raw_score),
        "recorded_at": parse_timestamp(raw_timestamp),
    }


def normalise_scores(scores: Optional[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    normalised: Dict[str, Dict[str, Any]] = {}
    if scores is None:
        return normalised
    if not isinstance(scores, dict):
        raise StudentError("Scores must be stored as an object.")
    for subject in SUBJECTS:
        if subject in scores:
            normalised[subject] = normalise_score_entry(scores[subject])
    return normalised


def validate_subject(subject: Any) -> str:
    raw = "" if subject is None else str(subject).strip().casefold()
    for item in SUBJECTS:
        if item.casefold() == raw:
            return item
    raise StudentError(f"Unknown subject. Choose one of: {', '.join(SUBJECTS)}.")


class Student:
    def __init__(
        self,
        student_id: Any,
        full_name: Any,
        class_form: Any,
        gender: Any,
        date_of_birth: Any,
        scores: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.student_id = validate_student_id(student_id)
        self.full_name = validate_name(full_name, "Full Name")
        self.class_form = validate_class_form(class_form)
        self.gender = validate_gender(gender)
        self.date_of_birth = validate_date_of_birth(date_of_birth)
        self.scores = normalise_scores(scores)

    def update_details(
        self,
        student_id: Any,
        full_name: Any,
        class_form: Any,
        gender: Any,
        date_of_birth: Any,
    ) -> None:
        self.student_id = validate_student_id(student_id)
        self.full_name = validate_name(full_name, "Full Name")
        self.class_form = validate_class_form(class_form)
        self.gender = validate_gender(gender)
        self.date_of_birth = validate_date_of_birth(date_of_birth)

    def set_score(self, subject: Any, score: Any, recorded_at: Optional[str] = None) -> None:
        subject_name = validate_subject(subject)
        self.scores[subject_name] = normalise_score_entry(
            {"value": score, "recorded_at": recorded_at}
        )

    def get_score(self, subject: Any) -> Optional[float]:
        subject_name = validate_subject(subject)
        entry = self.scores.get(subject_name)
        if entry is None:
            return None
        raw_score = entry.get("value") if isinstance(entry, Mapping) else entry
        return validate_score(raw_score)

    def missing_subjects(self) -> Tuple[str, ...]:
        return tuple(subject for subject in SUBJECTS if subject not in self.scores)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "class_form": self.class_form,
            "gender": self.gender,
            "date_of_birth": self.date_of_birth,
            "scores": {
                subject: dict(self.scores[subject])
                for subject in SUBJECTS
                if subject in self.scores
            },
        }

    @classmethod
    def from_dict(cls, record: Any) -> "Student":
        if not isinstance(record, dict):
            raise StudentError("Student record must be an object.")
        return cls(
            student_id=record.get("student_id"),
            full_name=record.get("full_name"),
            class_form=record.get("class_form"),
            gender=record.get("gender"),
            date_of_birth=record.get("date_of_birth"),
            scores=record.get("scores"),
        )

    def __str__(self) -> str:
        return f"{self.student_id} | {self.full_name} | {self.class_form}"
