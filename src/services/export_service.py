from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


class ExportService:
    STATUSES = [
        "новая",
        "назначена",
        "доставлена",
        "отменена"
    ]

    HEADERS = [
        "Номер заявки",
        "Имя получателя",
        "Адрес",
        "Крайняя дата доставки",
        "Статус",
        "Номер курьера"
    ]

    @staticmethod
    def _get(application, field):
        if isinstance(application, dict):
            return application.get(field)

        return getattr(application, field)

    @staticmethod
    def _parse_date(value):
        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        return date.fromisoformat(str(value))

    def export(self, applications, file_path, control_date,
               overwrite=False):
        path = Path(file_path)

        if path.exists() and not overwrite:
            raise FileExistsError(
                "Файл уже существует. Подтвердите перезапись."
            )

        control_date = self._parse_date(control_date)
        applications = list(applications)

        workbook = Workbook()

        # Лист с данными
        data_sheet = workbook.active
        data_sheet.title = "Данные"

        data_sheet.append(self.HEADERS)

        for cell in data_sheet[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal="center")

        for application in applications:
            deadline = self._get(application, "deadline")

            if isinstance(deadline, (date, datetime)):
                deadline = deadline.isoformat()

            data_sheet.append([
                self._get(application, "id"),
                self._get(application, "recipient_name"),
                self._get(application, "address"),
                deadline,
                self._get(application, "status"),
                self._get(application, "courier_id")
            ])

        # Лист с итогами
        summary_sheet = workbook.create_sheet("Итоги")
        summary_sheet.append(["Показатель", "Количество"])

        for cell in summary_sheet[1]:
            cell.font = Font(bold=True)

        for status in self.STATUSES:
            count = sum(
                1
                for application in applications
                if self._get(application, "status") == status
            )

            summary_sheet.append([status, count])

        overdue_count = 0

        for application in applications:
            status = self._get(application, "status")
            deadline = self._get(application, "deadline")

            if (
                status in ("новая", "назначена")
                and self._parse_date(deadline) < control_date
            ):
                overdue_count += 1

        summary_sheet.append([
            "Просроченные заявки",
            overdue_count
        ])

        path.parent.mkdir(parents=True, exist_ok=True)
        workbook.save(path)

        return path