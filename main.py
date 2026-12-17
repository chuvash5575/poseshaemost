#!/usr/bin/env python3
"""Точка входа в систему учета посещаемости."""

from app.database import Database
from app.interface import ConsoleInterface
from app.services import AttendanceService


def main() -> None:
    db = Database("data/attendance.db")
    try:
        db.init_schema()
        service = AttendanceService(db)
        interface = ConsoleInterface(service)
        interface.run()
    finally:
        db.close()


if __name__ == "__main__":
    main()
