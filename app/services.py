"""Бизнес-логика системы учета посещаемости."""

from typing import List, Optional, Tuple

from app.database import Database
from app.models import Attendance, Group, Student
from app.validators import (
    ValidationError,
    validate_date,
    validate_group_name,
    validate_id,
    validate_status,
    validate_student_name,
)


class AttendanceService:
    """Сервис управления посещаемостью."""

    def __init__(self, db: Database):
        self.db = db

    # --- Groups ---

    def create_group(self, name: str) -> Group:
        name = validate_group_name(name)
        group_id = self.db.add_group(name)
        return Group(id=group_id, name=name)

    def list_groups(self) -> List[Group]:
        return self.db.get_groups()

    def update_group(self, group_id: int, name: str) -> bool:
        name = validate_group_name(name)
        if self.db.get_group(group_id) is None:
            raise ValidationError(f"Группа с ID {group_id} не найдена.")
        return self.db.update_group(group_id, name)

    def delete_group(self, group_id: int) -> bool:
        if self.db.get_group(group_id) is None:
            raise ValidationError(f"Группа с ID {group_id} не найдена.")
        return self.db.delete_group(group_id)

    # --- Students ---

    def create_student(self, full_name: str, group_id: int) -> Student:
        full_name = validate_student_name(full_name)
        if self.db.get_group(group_id) is None:
            raise ValidationError(f"Группа с ID {group_id} не найдена.")
        student_id = self.db.add_student(full_name, group_id)
        return Student(id=student_id, full_name=full_name, group_id=group_id)

    def list_students(self, group_id: Optional[int] = None) -> List[Student]:
        return self.db.get_students(group_id)

    def search_students(self, query: str) -> List[Student]:
        if not query.strip():
            raise ValidationError("Поисковый запрос не может быть пустым.")
        return self.db.search_students(query)

    def update_student(self, student_id: int, full_name: str, group_id: int) -> bool:
        full_name = validate_student_name(full_name)
        if self.db.get_student(student_id) is None:
            raise ValidationError(f"Студент с ID {student_id} не найден.")
        if self.db.get_group(group_id) is None:
            raise ValidationError(f"Группа с ID {group_id} не найдена.")
        return self.db.update_student(student_id, full_name, group_id)

    def delete_student(self, student_id: int) -> bool:
        if self.db.get_student(student_id) is None:
            raise ValidationError(f"Студент с ID {student_id} не найден.")
        return self.db.delete_student(student_id)

    # --- Attendances ---

    def mark_attendance(
        self, student_id: int, lesson_date: str, status: str
    ) -> Attendance:
        if self.db.get_student(student_id) is None:
            raise ValidationError(f"Студент с ID {student_id} не найден.")
        lesson_date = validate_date(lesson_date)
        status = validate_status(status)
        try:
            att_id = self.db.add_attendance(student_id, lesson_date, status)
        except Exception as exc:
            if "UNIQUE" in str(exc).upper():
                raise ValidationError(
                    f"Запись о посещении студента {student_id} на {lesson_date} уже существует."
                )
            raise
        return Attendance(
            id=att_id, student_id=student_id, lesson_date=lesson_date, status=status
        )

    def list_attendances(
        self,
        student_id: Optional[int] = None,
        group_id: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> List[Tuple[Attendance, str, str]]:
        if date_from:
            date_from = validate_date(date_from)
        if date_to:
            date_to = validate_date(date_to)
        return self.db.get_attendances(student_id, group_id, date_from, date_to)

    def update_attendance(self, attendance_id: int, status: str) -> bool:
        status = validate_status(status)
        if not self.db.update_attendance(attendance_id, status):
            raise ValidationError(f"Запись о посещении с ID {attendance_id} не найдена.")
        return True

    def delete_attendance(self, attendance_id: int) -> bool:
        if not self.db.delete_attendance(attendance_id):
            raise ValidationError(f"Запись о посещении с ID {attendance_id} не найдена.")
        return True

    def get_stats(self, group_id: Optional[int] = None) -> List[dict]:
        return self.db.get_absence_stats(group_id)
