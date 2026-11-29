import json
import os
from pathlib import Path
from typing import Any, Iterable, List, Optional, Union

from student import Student, StudentError


class StorageError(Exception):
    pass


class StudentStore:
    def __init__(self, path: Optional[Union[str, Path]] = None) -> None:
        if path is None:
            self.path = Path(__file__).resolve().parent / "data" / "students.json"
        else:
            self.path = Path(path)

    def load(self) -> List[Student]:
        handle = None
        try:
            handle = open(self.path, "r", encoding="utf-8")
            payload = json.load(handle)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as exc:
            raise StorageError(f"Data file is not valid JSON: {exc}") from exc
        except OSError as exc:
            raise StorageError(f"Could not read data file: {exc}") from exc
        else:
            return self._decode(payload)
        finally:
            if handle is not None:
                handle.close()

    def save(self, students: Iterable[Student]) -> None:
        payload = {
            "version": 1,
            "students": [student.to_dict() for student in students],
        }
        directory = os.path.dirname(str(self.path))
        try:
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2, ensure_ascii=False)
                handle.write("\n")
        except OSError as exc:
            raise StorageError(f"Could not save data file: {exc}") from exc

    def _decode(self, payload: Any) -> List[Student]:
        if isinstance(payload, dict):
            records = payload.get("students", [])
        elif isinstance(payload, list):
            records = payload
        else:
            raise StorageError("Data file must contain a list or an object with a 'students' list.")

        if not isinstance(records, list):
            raise StorageError("The 'students' value in the data file must be a list.")

        students: List[Student] = []
        for index, record in enumerate(records, start=1):
            try:
                students.append(Student.from_dict(record))
            except StudentError as exc:
                raise StorageError(f"Invalid student record #{index}: {exc}") from exc
        return students
