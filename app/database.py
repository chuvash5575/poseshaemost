"""Модуль работы с базой данных SQLite."""

import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple

from app.models import Attendance, Group, Student


class Database:
    """Класс для работы с SQLite-базой данных."""

    def __init__(self, db_path: str = "data/attendance.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection: Optional[sqlite3.Connection] = None

    def connect(self) -> sqlite3.Connection:
        if self._connection is None:
            self._connection = sqlite3.connect(str(self.db_path))
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA foreign_keys = ON")
        return self._connection

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def init_schema(self) -> None:
        """Создание таблиц базы данных."""
        conn = self.connect()
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                group_id INTEGER NOT NULL,
                FOREIGN KEY (group_id) REFERENCES groups(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS attendances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                lesson_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('present', 'absent', 'late')),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                UNIQUE(student_id, lesson_date)
            );
            """
        )
        conn.commit()

    # --- Groups ---

    def add_group(self, name: str) -> int:
        conn = self.connect()
        cursor = conn.execute(
            "INSERT INTO groups (name) VALUES (?)", (name.strip(),)
        )
        conn.commit()
        return cursor.lastrowid

    def get_groups(self) -> List[Group]:
        conn = self.connect()
        rows = conn.execute("SELECT id, name FROM groups ORDER BY name").fetchall()
        return [Group(id=row["id"], name=row["name"]) for row in rows]

    def get_group(self, group_id: int) -> Optional[Group]:
        conn = self.connect()
        row = conn.execute(
            "SELECT id, name FROM groups WHERE id = ?", (group_id,)
        ).fetchone()
        if row is None:
            return None
        return Group(id=row["id"], name=row["name"])

    def update_group(self, group_id: int, name: str) -> bool:
        conn = self.connect()
        cursor = conn.execute(
            "UPDATE groups SET name = ? WHERE id = ?", (name.strip(), group_id)
        )
        conn.commit()
        return cursor.rowcount > 0

    def delete_group(self, group_id: int) -> bool:
        conn = self.connect()
        cursor = conn.execute("DELETE FROM groups WHERE id = ?", (group_id,))
        conn.commit()
        return cursor.rowcount > 0

    # --- Students ---

    def add_student(self, full_name: str, group_id: int) -> int:
        conn = self.connect()
        cursor = conn.execute(
            "INSERT INTO students (full_name, group_id) VALUES (?, ?)",
            (full_name.strip(), group_id),
        )
        conn.commit()
        return cursor.lastrowid

    def get_students(self, group_id: Optional[int] = None) -> List[Student]:
        conn = self.connect()
        if group_id is not None:
            rows = conn.execute(
                "SELECT id, full_name, group_id FROM students WHERE group_id = ? ORDER BY full_name",
                (group_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, full_name, group_id FROM students ORDER BY full_name"
            ).fetchall()
        return [
            Student(id=row["id"], full_name=row["full_name"], group_id=row["group_id"])
            for row in rows
        ]

    def get_student(self, student_id: int) -> Optional[Student]:
        conn = self.connect()
        row = conn.execute(
            "SELECT id, full_name, group_id FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        if row is None:
            return None
        return Student(
            id=row["id"], full_name=row["full_name"], group_id=row["group_id"]
        )

    def update_student(self, student_id: int, full_name: str, group_id: int) -> bool:
        conn = self.connect()
        cursor = conn.execute(
            "UPDATE students SET full_name = ?, group_id = ? WHERE id = ?",
            (full_name.strip(), group_id, student_id),
        )
        conn.commit()
        return cursor.rowcount > 0

    def delete_student(self, student_id: int) -> bool:
        conn = self.connect()
        cursor = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        return cursor.rowcount > 0

    def search_students(self, query: str) -> List[Student]:
        conn = self.connect()
        pattern = f"%{query.strip()}%"
        rows = conn.execute(
            "SELECT id, full_name, group_id FROM students WHERE full_name LIKE ? ORDER BY full_name",
            (pattern,),
        ).fetchall()
        return [
            Student(id=row["id"], full_name=row["full_name"], group_id=row["group_id"])
            for row in rows
        ]

    # --- Attendances ---

    def add_attendance(self, student_id: int, lesson_date: str, status: str) -> int:
        conn = self.connect()
        cursor = conn.execute(
            "INSERT INTO attendances (student_id, lesson_date, status) VALUES (?, ?, ?)",
            (student_id, lesson_date, status),
        )
        conn.commit()
        return cursor.lastrowid

    def get_attendances(
        self,
        student_id: Optional[int] = None,
        group_id: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> List[Tuple[Attendance, str, str]]:
        """Возвращает список (Attendance, student_name, group_name)."""
        conn = self.connect()
        sql = """
            SELECT a.id, a.student_id, a.lesson_date, a.status,
                   s.full_name, g.name AS group_name
            FROM attendances a
            JOIN students s ON s.id = a.student_id
            JOIN groups g ON g.id = s.group_id
            WHERE 1=1
        """
        params: list = []
        if student_id is not None:
            sql += " AND a.student_id = ?"
            params.append(student_id)
        if group_id is not None:
            sql += " AND s.group_id = ?"
            params.append(group_id)
        if date_from is not None:
            sql += " AND a.lesson_date >= ?"
            params.append(date_from)
        if date_to is not None:
            sql += " AND a.lesson_date <= ?"
            params.append(date_to)
        sql += " ORDER BY a.lesson_date DESC, s.full_name"
        rows = conn.execute(sql, params).fetchall()
        result = []
        for row in rows:
            att = Attendance(
                id=row["id"],
                student_id=row["student_id"],
                lesson_date=row["lesson_date"],
                status=row["status"],
            )
            result.append((att, row["full_name"], row["group_name"]))
        return result

    def update_attendance(self, attendance_id: int, status: str) -> bool:
        conn = self.connect()
        cursor = conn.execute(
            "UPDATE attendances SET status = ? WHERE id = ?", (status, attendance_id)
        )
        conn.commit()
        return cursor.rowcount > 0

    def delete_attendance(self, attendance_id: int) -> bool:
        conn = self.connect()
        cursor = conn.execute(
            "DELETE FROM attendances WHERE id = ?", (attendance_id,)
        )
        conn.commit()
        return cursor.rowcount > 0

    def get_absence_stats(self, group_id: Optional[int] = None) -> List[dict]:
        """Статистика пропусков по студентам."""
        conn = self.connect()
        sql = """
            SELECT s.id, s.full_name, g.name AS group_name,
                   COUNT(CASE WHEN a.status = 'absent' THEN 1 END) AS absences,
                   COUNT(CASE WHEN a.status = 'late' THEN 1 END) AS lates,
                   COUNT(a.id) AS total
            FROM students s
            JOIN groups g ON g.id = s.group_id
            LEFT JOIN attendances a ON a.student_id = s.id
        """
        params: list = []
        if group_id is not None:
            sql += " WHERE s.group_id = ?"
            params.append(group_id)
        sql += " GROUP BY s.id ORDER BY absences DESC, s.full_name"
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]
