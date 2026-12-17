"""Модели данных системы учета посещаемости."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Group:
    """Учебная группа."""

    id: Optional[int]
    name: str

    def __str__(self) -> str:
        return f"Группа {self.name}"


@dataclass
class Student:
    """Студент."""

    id: Optional[int]
    full_name: str
    group_id: int

    def __str__(self) -> str:
        return self.full_name


@dataclass
class Attendance:
    """Запись о посещении."""

    id: Optional[int]
    student_id: int
    lesson_date: date
    status: str  # present, absent, late

    STATUS_LABELS = {
        "present": "Присутствовал",
        "absent": "Отсутствовал",
        "late": "Опоздал",
    }

    def status_label(self) -> str:
        return self.STATUS_LABELS.get(self.status, self.status)

    def __str__(self) -> str:
        return f"{self.lesson_date}: {self.status_label()}"
