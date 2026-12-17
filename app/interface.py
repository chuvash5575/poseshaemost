"""Консольный пользовательский интерфейс."""

from app.services import AttendanceService
from app.validators import ValidationError, validate_id


class ConsoleInterface:
    """Консольное меню системы учета посещаемости."""

    def __init__(self, service: AttendanceService):
        self.service = service

    def run(self) -> None:
        print("=" * 50)
        print("  Система учета посещаемости студентов")
        print("=" * 50)
        while True:
            self._print_menu()
            choice = input("\nВыберите действие: ").strip()
            try:
                if choice == "1":
                    self._manage_groups()
                elif choice == "2":
                    self._manage_students()
                elif choice == "3":
                    self._manage_attendances()
                elif choice == "4":
                    self._show_stats()
                elif choice == "5":
                    self._search_students()
                elif choice == "0":
                    print("\nРабота завершена. До свидания!")
                    break
                else:
                    print("Неверный пункт меню. Попробуйте снова.")
            except ValidationError as e:
                print(f"\nОшибка: {e}")
            except Exception as e:
                print(f"\nНеожиданная ошибка: {e}")

    def _print_menu(self) -> None:
        print("\n" + "-" * 40)
        print("1. Управление группами")
        print("2. Управление студентами")
        print("3. Учет посещаемости")
        print("4. Статистика пропусков")
        print("5. Поиск студентов")
        print("0. Выход")
        print("-" * 40)

    # --- Groups ---

    def _manage_groups(self) -> None:
        while True:
            print("\n--- Группы ---")
            print("1. Список групп")
            print("2. Добавить группу")
            print("3. Изменить группу")
            print("4. Удалить группу")
            print("0. Назад")
            choice = input("Выбор: ").strip()
            if choice == "1":
                groups = self.service.list_groups()
                if not groups:
                    print("Группы отсутствуют.")
                else:
                    for g in groups:
                        print(f"  [{g.id}] {g.name}")
            elif choice == "2":
                name = input("Название группы: ")
                group = self.service.create_group(name)
                print(f"Группа создана: [{group.id}] {group.name}")
            elif choice == "3":
                gid = validate_id(input("ID группы: "), "ID группы")
                name = input("Новое название: ")
                self.service.update_group(gid, name)
                print("Группа обновлена.")
            elif choice == "4":
                gid = validate_id(input("ID группы: "), "ID группы")
                self.service.delete_group(gid)
                print("Группа удалена.")
            elif choice == "0":
                break

    # --- Students ---

    def _manage_students(self) -> None:
        while True:
            print("\n--- Студенты ---")
            print("1. Список всех студентов")
            print("2. Студенты группы")
            print("3. Добавить студента")
            print("4. Изменить студента")
            print("5. Удалить студента")
            print("0. Назад")
            choice = input("Выбор: ").strip()
            if choice == "1":
                students = self.service.list_students()
                self._print_students(students)
            elif choice == "2":
                gid = validate_id(input("ID группы: "), "ID группы")
                students = self.service.list_students(gid)
                self._print_students(students)
            elif choice == "3":
                name = input("ФИО студента: ")
                gid = validate_id(input("ID группы: "), "ID группы")
                student = self.service.create_student(name, gid)
                print(f"Студент добавлен: [{student.id}] {student.full_name}")
            elif choice == "4":
                sid = validate_id(input("ID студента: "), "ID студента")
                name = input("Новое ФИО: ")
                gid = validate_id(input("ID группы: "), "ID группы")
                self.service.update_student(sid, name, gid)
                print("Данные студента обновлены.")
            elif choice == "5":
                sid = validate_id(input("ID студента: "), "ID студента")
                self.service.delete_student(sid)
                print("Студент удален.")
            elif choice == "0":
                break

    def _print_students(self, students) -> None:
        if not students:
            print("Студенты отсутствуют.")
            return
        for s in students:
            print(f"  [{s.id}] {s.full_name} (группа {s.group_id})")

    # --- Attendances ---

    def _manage_attendances(self) -> None:
        while True:
            print("\n--- Посещаемость ---")
            print("1. Отметить посещение")
            print("2. Просмотр записей")
            print("3. Изменить статус")
            print("4. Удалить запись")
            print("0. Назад")
            choice = input("Выбор: ").strip()
            if choice == "1":
                sid = validate_id(input("ID студента: "), "ID студента")
                date_str = input("Дата (ГГГГ-ММ-ДД): ")
                print("Статус: 1/п — присутствовал, 2/о — отсутствовал, 3/оп — опоздал")
                status = input("Статус: ")
                att = self.service.mark_attendance(sid, date_str, status)
                print(f"Запись создана: [{att.id}] {att.status_label()}")
            elif choice == "2":
                print("Фильтры (оставьте пустым для пропуска):")
                sid_raw = input("ID студента: ").strip()
                gid_raw = input("ID группы: ").strip()
                d_from = input("Дата от: ").strip() or None
                d_to = input("Дата до: ").strip() or None
                sid = validate_id(sid_raw, "ID студента") if sid_raw else None
                gid = validate_id(gid_raw, "ID группы") if gid_raw else None
                records = self.service.list_attendances(sid, gid, d_from, d_to)
                if not records:
                    print("Записи не найдены.")
                else:
                    for att, sname, gname in records:
                        print(
                            f"  [{att.id}] {att.lesson_date} | {sname} ({gname}) | {att.status_label()}"
                        )
            elif choice == "3":
                aid = validate_id(input("ID записи: "), "ID записи")
                print("Статус: 1/п — присутствовал, 2/о — отсутствовал, 3/оп — опоздал")
                status = input("Новый статус: ")
                self.service.update_attendance(aid, status)
                print("Статус обновлен.")
            elif choice == "4":
                aid = validate_id(input("ID записи: "), "ID записи")
                self.service.delete_attendance(aid)
                print("Запись удалена.")
            elif choice == "0":
                break

    # --- Stats ---

    def _show_stats(self) -> None:
        print("\n--- Статистика пропусков ---")
        gid_raw = input("ID группы (пусто — все): ").strip()
        gid = validate_id(gid_raw, "ID группы") if gid_raw else None
        stats = self.service.get_stats(gid)
        if not stats:
            print("Данные отсутствуют.")
            return
        print(f"{'ФИО':<30} {'Группа':<12} {'Пропуски':>8} {'Опоздания':>10} {'Всего':>6}")
        print("-" * 70)
        for row in stats:
            print(
                f"{row['full_name']:<30} {row['group_name']:<12} "
                f"{row['absences']:>8} {row['lates']:>10} {row['total']:>6}"
            )

    # --- Search ---

    def _search_students(self) -> None:
        query = input("Поиск по ФИО: ")
        students = self.service.search_students(query)
        self._print_students(students)
