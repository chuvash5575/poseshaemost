"""Автоматизированные тесты модуля валидации."""

import pytest

from app.validators import (
    ValidationError,
    validate_date,
    validate_group_name,
    validate_id,
    validate_status,
    validate_student_name,
)


class TestValidateGroupName:
    def test_valid(self):
        assert validate_group_name("ИСП-21") == "ИСП-21"

    def test_empty(self):
        with pytest.raises(ValidationError):
            validate_group_name("  ")

    def test_too_short(self):
        with pytest.raises(ValidationError):
            validate_group_name("А")


class TestValidateStudentName:
    def test_valid(self):
        assert validate_student_name("Иванов Иван") == "Иванов Иван"

    def test_empty(self):
        with pytest.raises(ValidationError):
            validate_student_name("")


class TestValidateDate:
    def test_valid(self):
        assert validate_date("2026-12-01") == "2026-12-01"

    def test_invalid(self):
        with pytest.raises(ValidationError):
            validate_date("01.12.2026")


class TestValidateStatus:
    def test_present(self):
        assert validate_status("п") == "present"
        assert validate_status("1") == "present"

    def test_absent(self):
        assert validate_status("о") == "absent"

    def test_late(self):
        assert validate_status("оп") == "late"

    def test_invalid(self):
        with pytest.raises(ValidationError):
            validate_status("unknown")


class TestValidateId:
    def test_valid(self):
        assert validate_id("5") == 5

    def test_not_digit(self):
        with pytest.raises(ValidationError):
            validate_id("abc")

    def test_zero(self):
        with pytest.raises(ValidationError):
            validate_id("0")
