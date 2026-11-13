from src.models.application import Application
from src.models.courier import Courier
from src.services.search_service import SearchService
from src.core.filter_manager import filter_applications
from src.core.overdue_manager import is_overdue
from src.services.import_service import ImportService
from src.services.export_service import ExportService


class ConsoleMenu:


    def __init__(self, delivery_service, courier_service, settings, logger):
        self.delivery = delivery_service
        self.couriers = courier_service
        self.settings = settings
        self.logger = logger
        self.search = SearchService(delivery_service)
        self.importer = ImportService(delivery_service.applications_path)
        self.running = True


    @staticmethod
    def _ask(prompt):
        return input(prompt).strip()


    def _run_action(self, operation, callback):
        try:
            result = callback()
            self.logger.info("%s | успешно", operation)
            if result is not None:
                print(result)
        except (ValueError, TypeError, OSError, FileExistsError) as error:
            self.logger.warning("%s | ошибка: %s", operation, error)
            print(f"Ошибка: {error}")


    def show_applications(self):
        applications = self.delivery.get_all()
        if not applications:
            print("Заявок пока нет.")
            return
        for item in sorted(applications, key=lambda a: (a.deadline, a.id)):
            print(
                f"{item.id} | {item.recipient_name} | {item.address} | "
                f"{item.deadline.isoformat()} | {item.status} | "
                f"{item.courier_id or 'без курьера'}"
            )


    def register_application(self):
        application = Application(
            id=self._ask("Номер заявки: "),
            recipient_name=self._ask("Имя получателя: "),
            address=self._ask("Адрес: "),
            deadline=self._ask("Крайняя дата (ГГГГ-ММ-ДД): "),
        )
        self.delivery.register_application(application)
        return f"Заявка {application.id} сохранена."


    def search_application(self):
        query = self._ask("Номер заявки или часть имени: ")
        found = self.search.search(query)
        if not found:
            print("Совпадений не найдено.")
            return
        for item in found:
            print(
                f"{item.id} | {item.recipient_name} | {item.address} | "
                f"{item.deadline.isoformat()} | {item.status} | "
                f"{item.courier_id or 'без курьера'}"
            )


    def register_courier(self):
        courier = Courier(
            id=self._ask("Номер курьера: "),
            name=self._ask("Имя курьера: "),
        )
        self.couriers.register_courier(courier)
        return f"Курьер {courier.id} зарегистрирован."


    def show_couriers(self):
        couriers = self.couriers.get_all()
        if not couriers:
            print("Курьеров пока нет.")
            return
        for courier in couriers:
            state = "свободен" if self.couriers.is_available(courier.id) else "занят"
            print(f"{courier.id} | {courier.name} | {state}")


    def _build_selection(self):
        status = self._ask("Статус (Enter — любой): ")
        courier_id = self._ask("Номер курьера (Enter — любой): ")
        control_date = self._ask("Контрольная дата (ГГГГ-ММ-ДД): ")
        known_ids = [courier.id for courier in self.couriers.get_all()]
        selected = filter_applications(
            self.delivery.get_all(), status, courier_id, known_ids
        )
        return selected, control_date


    def show_filtered(self):
        selected, control_date = self._build_selection()
        if not selected:
            print("Заявки по заданным фильтрам не найдены.")
            return selected
        for item in selected:
            overdue_mark = " [ПРОСРОЧЕНА]" if is_overdue(item, control_date) else ""
            print(
                f"{item.id} | {item.recipient_name} | {item.address} | "
                f"{item.deadline.isoformat()} | {item.status} | "
                f"{item.courier_id or 'без курьера'}{overdue_mark}"
            )
        return selected


    def import_applications(self):
        path = self._ask("Путь к CSV для импорта: ")
        result = self.importer.import_file(path)
        if result.success:
            return f"Импорт завершён. Добавлено заявок: {result.imported_count}."
        print("Файл не импортирован:")
        for error in result.errors:
            print(f"- {error}")
        raise ValueError("Импорт отклонён; сохранённые данные не изменены")


    def export_applications(self):
        selected, control_date = self._build_selection()
        output = self.settings["report_path"]
        overwrite = False
        from pathlib import Path
        if Path(output).exists():
            answer = self._ask("Файл существует. Перезаписать? (да/нет): ").casefold()
            if answer != "да":
                print("Выгрузка отменена.")
                return
            overwrite = True
        result = ExportService.export_to_xlsx(
            selected, output, control_date, overwrite=overwrite
        )
        return f"Отчёт сохранён: {result}"


    def show_overdue(self):
        control_date = self._ask("Контрольная дата (ГГГГ-ММ-ДД): ")
        overdue = self.delivery.get_overdue(control_date)
        if not overdue:
            print("Просроченных заявок нет.")
            return
        for item in overdue:
            print(f"{item.id} | {item.recipient_name} | {item.deadline.isoformat()}")


    def print_menu(self):
        print("""
1 — Зарегистрировать заявку
2 — Найти заявку
3 — Показать заявки с фильтрами
4 — Зарегистрировать курьера
5 — Показать курьеров
6 — Назначить курьера
7 — Завершить доставку
8 — Отменить заявку
9 — Показать просроченные заявки
10 — Импорт заявок из CSV
11 — Выгрузить текущий список в XLSX
0 — Выход
""")


    def run(self):
        actions = {
            "1": ("Регистрация заявки", self.register_application),
            "2": ("Поиск заявки", self.search_application),
            "3": ("Фильтрация заявок", self.show_filtered),
            "4": ("Регистрация курьера", self.register_courier),
            "5": ("Список курьеров", self.show_couriers),
            "6": ("Назначение курьера", lambda: self.delivery.assign_courier(
                self._ask("Номер заявки: "), self._ask("Номер курьера: ")
            )),
            "7": ("Завершение доставки", lambda: self.delivery.complete_delivery(
                self._ask("Номер заявки: ")
            )),
            "8": ("Отмена заявки", lambda: self.delivery.cancel_delivery(
                self._ask("Номер заявки: ")
            )),
            "9": ("Просроченные заявки", self.show_overdue),
            "10": ("Импорт заявок", self.import_applications),
            "11": ("Выгрузка XLSX", self.export_applications),
        }
        while self.running:
            self.print_menu()
            choice = self._ask("Выберите команду: ")
            if choice == "0":
                self.running = False
                print("Работа программы завершена.")
            elif choice in actions:
                name, action = actions[choice]
                self._run_action(name, action)
            else:
                print("Неизвестная команда. Выберите пункт из меню.")