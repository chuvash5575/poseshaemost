"""Автоматизированные тесты бизнес-логики."""

import os
import tempfile

import pytest

from app.database import Database
from app.services import AttendanceService
from app.validators import ValidationError


@pytest.fixture
def service():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db = Database(path)
    db.init_schema()
    svc = AttendanceService(db)
    yield svc
    db.close()
    os.unlink(path)


class TestGroups:
    def test_create_and_list(self, service):
        g = service.create_group("ИСП-21")
        assert g.id is not None
        assert g.name == "ИСП-21"
        groups = service.list_groups()
        assert len(groups) == 1

    def test_update(self, service):
        g = service.create_group("ИСП-21")
        assert service.update_group(g.id, "ИСП-22")
        groups = service.list_groups()
        assert groups[0].name == "ИСП-22"

    def test_delete(self, service):
        g = service.create_group("ИСП-21")
        assert service.delete_group(g.id)
        assert service.list_groups() == []

    def test_delete_nonexistent(self, service):
        with pytest.raises(ValidationError):
            service.delete_group(999)


class TestStudents:
    def test_create(self, service):
        g = service.create_group("ИСП-21")
        s = service.create_student("Иванов Иван", g.id)
        assert s.id is not None
        assert s.full_name == "Иванов Иван"

    def test_search(self, service):
        g = service.create_group("ИСП-21")
        service.create_student("Иванов Иван", g.id)
        service.create_student("Петров Петр", g.id)
        results = service.search_students("Иван")
        assert len(results) == 1
        assert results[0].full_name == "Иванов Иван"

    def test_create_invalid_group(self, service):
        with pytest.raises(ValidationError):
            service.create_student("Иванов", 999)


class TestAttendances:
    def test_mark(self, service):
        g = service.create_group("ИСП-21")
        s = service.create_student("Иванов Иван", g.id)
        att = service.mark_attendance(s.id, "2026-12-01", "п")
        assert att.status == "present"

    def test_duplicate(self, service):
        g = service.create_group("ИСП-21")
        s = service.create_student("Иванов Иван", g.id)
        service.mark_attendance(s.id, "2026-12-01", "п")
        with pytest.raises(ValidationError):
            service.mark_attendance(s.id, "2026-12-01", "о")

    def test_stats(self, service):
        g = service.create_group("ИСП-21")
        s = service.create_student("Иванов Иван", g.id)
        service.mark_attendance(s.id, "2026-12-01", "о")
        service.mark_attendance(s.id, "2026-12-02", "п")
        stats = service.get_stats()
        assert len(stats) == 1
        assert stats[0]["absences"] == 1
        assert stats[0]["total"] == 2
