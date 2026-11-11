import os
import tempfile
from datetime import date
from pathlib import Path

from openpyxl import Workbook

from src.core.date_validator import parse_date


STATUSES = [
    "новая",
    "назначена",
    "доставлена",
    "отменена",
]

DATA_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
    "status",
    "courier_id",
    "overdue",
]


class ExportService:
    @staticmethod
    def _get_value(application, field):
        if isinstance(application, dict):
            return application.get(field)

        return getattr(application, field, None)

    @classmethod
    def _is_overdue(cls, application, control_date):
        status = cls._get_value(application, "status")

        if status not in ("новая", "назначена"):
            return False

        deadline = parse_date(
            cls._get_value(application, "deadline")
        )

        return deadline < control_date

    @classmethod
    def export_to_xlsx(
        cls,
        applications,
        output_path,
        control_date,
        overwrite=False,
    ):
        output_path = Path(output_path)
        control_date = parse_date(control_date)

        if output_path.exists() and not overwrite:
            raise FileExistsError(
                "Файл уже существует. Подтвердите перезапись."
            )

        applications = list(applications)

        workbook = Workbook()

        data_sheet = workbook.active
        data_sheet.title = "Данные"

        data_sheet.append(DATA_HEADERS)

        counts = {status: 0 for status in STATUSES}
        overdue_count = 0

        for application in applications:
            status = cls._get_value(application, "status")

            if status not in counts:
                raise ValueError(
                    f"Неизвестный статус заявки: {status}"
                )

            is_overdue = cls._is_overdue(
                application,
                control_date,
            )

            counts[status] += 1

            if is_overdue:
                overdue_count += 1

            data_sheet.append([
                cls._get_value(application, "id"),
                cls._get_value(application, "recipient_name"),
                cls._get_value(application, "address"),
                parse_date(
                    cls._get_value(application, "deadline")
                ).isoformat(),
                status,
                cls._get_value(application, "courier_id") or "",
                "Да" if is_overdue else "Нет",
            ])

        summary_sheet = workbook.create_sheet("Итоги")

        summary_sheet.append(["Показатель", "Количество"])

        for status in STATUSES:
            summary_sheet.append([
                status,
                counts[status],
            ])

        summary_sheet.append([
            "Просроченные заявки",
            overdue_count,
        ])

        summary_sheet.append([
            "Всего заявок",
            len(applications),
        ])

        output_path.parent.mkdir(parents=True, exist_ok=True)

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".xlsx",
                prefix=f"{output_path.stem}_",
                dir=output_path.parent,
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)

            workbook.save(temp_path)
            workbook.close()

            os.replace(temp_path, output_path)

        except Exception:
            workbook.close()

            if temp_path is not None and temp_path.exists():
                temp_path.unlink()

            raise

        return output_path