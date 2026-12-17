"""Модуль проверки входных данных."""

from datetime import datetime
from typing import Tuple


class ValidationError(Exception):
    """Ошибка валидации данных."""

    pass


def validate_group_name(name: str) -> str:
    name = name.strip()
    if not name:
        raise ValidationError("Название группы не может быть пустым.")
    if len(name) < 2:
        raise ValidationError("Название группы должно содержать не менее 2 символов.")
    if len(name) > 50:
        raise ValidationError("Название группы не должно превышать 50 символов.")
    return name


def validate_student_name(name: str) -> str:
    name = name.strip()
    if not name:
        raise ValidationError("ФИО студента не может быть пустым.")
    if len(name) < 3:
        raise ValidationError("ФИО должно содержать не менее 3 символов.")
    if len(name) > 100:
        raise ValidationError("ФИО не должно превышать 100 символов.")
    return name


def validate_date(date_str: str) -> str:
    date_str = date_str.strip()
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValidationError(
            "Неверный формат даты. Используйте ГГГГ-ММ-ДД (например, 2026-12-01)."
        )
    return date_str


def validate_status(status: str) -> str:
    status = status.strip().lower()
    allowed = {"present", "absent", "late", "п", "о", "оп", "1", "2", "3"}
    mapping = {
        "п": "present",
        "о": "absent",
        "оп": "late",
        "1": "present",
        "2": "absent",
        "3": "late",
        "present": "present",
        "absent": "absent",
        "late": "late",
    }
    if status not in allowed:
        raise ValidationError(
            "Статус должен быть: present/п/1 (присутствовал), "
            "absent/о/2 (отсутствовал), late/оп/3 (опоздал)."
        )
    return mapping[status]


def validate_id(value: str, field_name: str = "ID") -> int:
    value = value.strip()
    if not value.isdigit():
        raise ValidationError(f"{field_name} должен быть целым числом.")
    num = int(value)
    if num <= 0:
        raise ValidationError(f"{field_name} должен быть положительным числом.")
    return num
