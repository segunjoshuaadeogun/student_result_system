from typing import Callable, Dict, List, Optional, Tuple

from reports import (
    ReportError,
    build_full_report,
    build_results_report,
    build_statistics_report,
    build_student_report,
    export_results_csv,
    save_text_report,
    student_table,
)
from results import sorted_students
from storage import StorageError, StudentStore
from student import (
    SUBJECTS,
    Student,
    StudentError,
    validate_class_form,
    validate_date_of_birth,
    validate_gender,
    validate_name,
    validate_student_id,
)


def pause() -> None:
    try:
        input("\nPress Enter to continue...")
    except EOFError:
        print()


def read_required(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty.")


def prompt_int(prompt: str, low: int, high: int) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            number = int(raw)
        except ValueError:
            print("Please enter a whole number.")
        else:
            if low <= number <= high:
                return number
            print(f"Please enter a number between {low} and {high}.")


class ResultSystemApp:
    def __init__(self) -> None:
        self.store = StudentStore()
        self.students: List[Student] = []
        self._storage_ok = True

    def run(self) -> None:
        print("=" * 64)
        print("STUDENT RESULT MANAGEMENT SYSTEM")
        print("Adeogun Segun Joshua - 24/sci01/012")
        print("=" * 64)

        try:
            self.students = self.store.load()
        except StorageError as exc:
            self._storage_ok = False
            print(f"Warning: {exc}")
            print("Starting with an empty student list. Existing data was not overwritten.")
        except OSError as exc:
            self._storage_ok = False
            print(f"Warning: {exc}")
        else:
            print(f"Loaded {len(self.students)} student(s) from storage.")
        finally:
            print(f"Data file: {self.store.path}")

        while True:
            print("\nMAIN MENU")
            options: List[Tuple[str, str]] = [
                ("1", "Student management"),
                ("2", "Results and scores"),
                ("3", "Reports and analysis"),
                ("4", "Save data now"),
                ("5", "Exit"),
            ]
            for key, label in options:
                print(f"  {key}. {label}")

            choice = input("Select an option: ").strip()
            if choice == "5":
                self._save_data()
                print("Goodbye!")
                break
            if choice == "4":
                self._save_data()
                pause()
                continue

            handlers: Dict[str, Callable[[], None]] = {
                "1": self.student_menu,
                "2": self.results_menu,
                "3": self.reports_menu,
            }
            handler = handlers.get(choice)
            if handler is None:
                print("Invalid option. Please try again.")
                pause()
                continue

            try:
                handler()
            except (StudentError, StorageError, ReportError, ValueError) as exc:
                print(f"Error: {exc}")
            except (KeyboardInterrupt, EOFError):
                print("\nOperation cancelled.")
            pause()

    def _run_menu(
        self,
        title: str,
        options: List[Tuple[str, str]],
        handlers: Dict[str, Callable[[], None]],
    ) -> None:
        while True:
            print(f"\n{title}")
            for key, label in options:
                print(f"  {key}. {label}")
            print("  0. Back")

            choice = input("Select an option: ").strip()
            if choice == "0":
                return
            handler = handlers.get(choice)
            if handler is None:
                print("Invalid option. Please try again.")
                pause()
                continue
            try:
                handler()
            except (StudentError, StorageError, ReportError, ValueError) as exc:
                print(f"Error: {exc}")
            except (KeyboardInterrupt, EOFError):
                print("\nOperation cancelled.")
            pause()

    def student_menu(self) -> None:
        options = [
            ("1", "Add a new student"),
            ("2", "View all students"),
            ("3", "Search for a student"),
            ("4", "Update student information"),
            ("5", "Delete a student"),
        ]
        handlers = {
            "1": self.add_student,
            "2": self.view_students,
            "3": self.search_student,
            "4": self.update_student,
            "5": self.delete_student,
        }
        self._run_menu("STUDENT MANAGEMENT", options, handlers)

    def results_menu(self) -> None:
        options = [
            ("1", "Record scores for a student"),
            ("2", "Update one subject score"),
            ("3", "View individual report card"),
        ]
        handlers = {
            "1": self.record_scores,
            "2": self.update_single_score,
            "3": self.view_report_card,
        }
        self._run_menu("RESULTS AND SCORES", options, handlers)

    def reports_menu(self) -> None:
        options = [
            ("1", "List results by average"),
            ("2", "List students by name"),
            ("3", "Show class statistics"),
            ("4", "Generate and save full text report"),
            ("5", "Export results to CSV"),
        ]
        handlers = {
            "1": self.list_results_by_average,
            "2": self.list_students_by_name,
            "3": self.show_statistics,
            "4": self.generate_full_report,
            "5": self.export_csv,
        }
        self._run_menu("REPORTS AND ANALYSIS", options, handlers)

    def _save_data(self, announce: bool = True) -> bool:
        if not self._storage_ok:
            print("Data was not saved because the existing data file could not be read safely.")
            return False
        try:
            self.store.save(self.students)
        except StorageError as exc:
            print(f"Warning: {exc}")
            return False
        else:
            if announce:
                print("Data saved successfully.")
            return True

    def _prompt_validated(self, prompt: str, validator: Callable[[str], str]) -> str:
        while True:
            try:
                return validator(read_required(prompt))
            except StudentError as exc:
                print(exc)

    def _prompt_optional_validated(
        self,
        label: str,
        validator: Callable[[str], str],
        current: str,
    ) -> str:
        suffix = f" [{current}]" if current else ""
        while True:
            raw = input(f"{label}{suffix}: ").strip()
            if not raw:
                return current
            try:
                return validator(raw)
            except StudentError as exc:
                print(exc)

    def _prompt_student_id(
        self,
        prompt: str,
        current_id: Optional[str] = None,
        allow_blank: bool = False,
    ) -> str:
        while True:
            raw = input(prompt).strip()
            if allow_blank and not raw:
                if current_id is None:
                    raise StudentError("Student ID is required.")
                return current_id
            try:
                value = validate_student_id(raw)
            except StudentError as exc:
                print(exc)
                continue
            duplicate = any(
                student.student_id == value and student.student_id != current_id
                for student in self.students
            )
            if duplicate:
                print("A student with that Student ID already exists.")
                continue
            return value

    def _prompt_gender(self, current: Optional[str] = None, allow_blank: bool = False) -> str:
        suffix = f" [{current}]" if current else ""
        while True:
            raw = input(f"Gender (Male/Female/Other){suffix}: ").strip()
            if allow_blank and not raw and current is not None:
                return current
            try:
                return validate_gender(raw)
            except StudentError as exc:
                print(exc)

    def _prompt_date_of_birth(
        self,
        current: Optional[str] = None,
        allow_blank: bool = False,
    ) -> str:
        suffix = f" [{current}]" if current else ""
        while True:
            raw = input(f"Date of Birth (YYYY-MM-DD){suffix}: ").strip()
            if allow_blank and not raw and current is not None:
                return current
            try:
                return validate_date_of_birth(raw)
            except StudentError as exc:
                print(exc)

    def _find_students(self, term: str) -> List[Student]:
        needle = term.strip().casefold()
        return [
            student
            for student in self.students
            if needle in student.student_id.casefold() or needle in student.full_name.casefold()
        ]

    def _select_student(self) -> Optional[Student]:
        matches = sorted_students(
            self._find_students(read_required("Enter Student ID or name: ")),
            "name",
        )
        if not matches:
            print("No matching student was found.")
            return None
        if len(matches) == 1:
            return matches[0]

        print("\nMultiple students matched your search:")
        print(student_table(matches))
        while True:
            requested = input("Enter the exact Student ID, or 'q' to cancel: ").strip().upper()
            if requested in ("Q", "QUIT", "CANCEL", "EXIT"):
                return None
            for student in matches:
                if student.student_id == requested:
                    return student
            print("That Student ID is not in the matched list.")

    def add_student(self) -> None:
        print("\nADD NEW STUDENT")
        student_id = self._prompt_student_id("Student ID: ")
        full_name = self._prompt_validated("Full Name: ", validate_name)
        class_form = self._prompt_validated("Class/Form: ", validate_class_form)
        gender = self._prompt_gender()
        date_of_birth = self._prompt_date_of_birth()
        student = Student(student_id, full_name, class_form, gender, date_of_birth)
        self.students.append(student)
        print(f"Student added successfully: {student}")
        self._save_data(announce=False)

    def view_students(self) -> None:
        print(student_table(sorted_students(self.students, "name")))

    def search_student(self) -> None:
        matches = sorted_students(
            self._find_students(read_required("Enter Student ID or name to search: ")),
            "name",
        )
        if not matches:
            print("No matching student was found.")
            return
        print(student_table(matches))

    def update_student(self) -> None:
        student = self._select_student()
        if student is None:
            return
        print("\nLeave a field blank to keep its current value.")
        student_id = self._prompt_student_id(
            f"Student ID [{student.student_id}]: ",
            current_id=student.student_id,
            allow_blank=True,
        )
        full_name = self._prompt_optional_validated("Full Name", validate_name, student.full_name)
        class_form = self._prompt_optional_validated(
            "Class/Form",
            validate_class_form,
            student.class_form,
        )
        gender = self._prompt_gender(current=student.gender, allow_blank=True)
        date_of_birth = self._prompt_date_of_birth(
            current=student.date_of_birth,
            allow_blank=True,
        )
        student.update_details(student_id, full_name, class_form, gender, date_of_birth)
        print("Student information updated successfully.")
        self._save_data(announce=False)

    def delete_student(self) -> None:
        student = self._select_student()
        if student is None:
            return
        confirmation = input(f"Type DELETE to remove {student.full_name} ({student.student_id}): ").strip().upper()
        if confirmation != "DELETE":
            print("Deletion cancelled.")
            return
        self.students.remove(student)
        print("Student record deleted successfully.")
        self._save_data(announce=False)

    def record_scores(self) -> None:
        student = self._select_student()
        if student is None:
            return
        print("\nEnter a score for each subject. Press Enter to keep the current score.")
        for subject in SUBJECTS:
            current = student.get_score(subject)
            hint = "" if current is None else f" [current: {current:.2f}]"
            while True:
                raw = input(f"{subject}{hint}: ").strip()
                if not raw:
                    break
                try:
                    student.set_score(subject, raw)
                except StudentError as exc:
                    print(exc)
                    continue
                break

        missing = student.missing_subjects()
        if missing:
            print(f"Scores saved. Missing subjects: {', '.join(missing)}")
        else:
            print("All five subject scores have been recorded.")
        self._save_data(announce=False)

    def update_single_score(self) -> None:
        student = self._select_student()
        if student is None:
            return
        print("\nSelect a subject to update:")
        for index, subject in enumerate(SUBJECTS, start=1):
            current = student.get_score(subject)
            display = "N/A" if current is None else f"{current:.2f}"
            print(f"  {index}. {subject} - {display}")
        subject_number = prompt_int("Subject number: ", 1, len(SUBJECTS))
        subject = SUBJECTS[subject_number - 1]
        score = read_required(f"New score for {subject} (0-100): ")
        student.set_score(subject, score)
        print(f"{subject} score updated for {student.full_name}.")
        self._save_data(announce=False)

    def view_report_card(self) -> None:
        student = self._select_student()
        if student is None:
            return
        print("\n" + build_student_report(student))

    def list_results_by_average(self) -> None:
        print("\n" + build_results_report(self.students, "average"))

    def list_students_by_name(self) -> None:
        print("\n" + build_results_report(self.students, "name"))

    def show_statistics(self) -> None:
        print("\n" + build_statistics_report(self.students))

    def generate_full_report(self) -> None:
        if not self.students:
            print("There are no students to include in the report.")
            return
        text = build_full_report(self.students)
        filename = input("Report filename (blank for automatic name): ").strip()
        try:
            target = save_text_report(text, filename or None)
        except ReportError as exc:
            print(f"Error: {exc}")
            return
        print(f"Full report saved to: {target}")

    def export_csv(self) -> None:
        filename = input("CSV filename (blank for automatic name): ").strip()
        try:
            target = export_results_csv(self.students, filename or None)
        except ReportError as exc:
            print(f"Error: {exc}")
            return
        print(f"CSV report saved to: {target}")


if __name__ == "__main__":
    ResultSystemApp().run()
