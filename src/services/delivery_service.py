from pathlib import Path

from src.core.overdue_manager import get_overdue_applications
from src.core.status_manager import (
    change_status,
    validate_new_application,
)
from src.models.application import Application
from src.storage.csv_storage import CSVStorage


APPLICATION_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
    "status",
    "courier_id",
]

COURIER_HEADERS = ["id", "name"]


class DeliveryService:
    def __init__(
        self,
        applications_path,
        couriers_path,
        storage=CSVStorage,
    ):
        self.applications_path = Path(applications_path)
        self.couriers_path = Path(couriers_path)
        self.storage = storage

    def _read_application_rows(self):
        return self.storage.read_rows(
            self.applications_path,
            APPLICATION_HEADERS,
        )

    def _write_application_rows(self, rows):
        self.storage.write_rows(
            self.applications_path,
            rows,
            APPLICATION_HEADERS,
        )

    def _read_courier_rows(self):
        return self.storage.read_rows(
            self.couriers_path,
            COURIER_HEADERS,
        )

    @staticmethod
    def _to_application(row):
        if isinstance(row, Application):
            return row

        return Application.from_dict(row)

    def get_all(self):
        return [
            self._to_application(row)
            for row in self._read_application_rows()
        ]

    def get_by_id(self, application_id):
        wanted = str(application_id or "").strip()

        for application in self.get_all():
            if application.id == wanted:
                return application

        return None

    def register_application(self, application):
        if isinstance(application, dict):
            application = Application.from_dict(application)

        if not isinstance(application, Application):
            raise TypeError(
                "Ожидается объект Application или словарь"
            )

        validate_new_application(application)

        rows = self._read_application_rows()

        if any(
            str(row.get("id") or "").strip() == application.id
            for row in rows
        ):
            raise ValueError(
                f"Заявка с номером {application.id} уже существует"
            )

        rows.append(application.to_dict())
        self._write_application_rows(rows)

        return application

    def is_courier_available(self, courier_id):
        courier_id = str(courier_id or "").strip()

        couriers = self._read_courier_rows()

        if not any(
            str(row.get("id") or "").strip() == courier_id
            for row in couriers
        ):
            return False

        applications = self._read_application_rows()

        return not any(
            str(row.get("courier_id") or "").strip() == courier_id
            and row.get("status") == "назначена"
            for row in applications
        )

    def assign_courier(self, application_id, courier_id):
        application_id = str(application_id or "").strip()
        courier_id = str(courier_id or "").strip()

        if not application_id or not courier_id:
            raise ValueError(
                "Необходимо указать заявку и курьера"
            )

        rows = self._read_application_rows()
        couriers = self._read_courier_rows()

        target = next(
            (
                row for row in rows
                if str(row.get("id") or "").strip()
                == application_id
            ),
            None,
        )

        if target is None:
            raise ValueError(
                f"Заявка {application_id} не найдена"
            )

        if target.get("status") != "новая":
            raise ValueError(
                "Назначить курьера можно только на новую заявку"
            )

        if not any(
            str(row.get("id") or "").strip() == courier_id
            for row in couriers
        ):
            raise ValueError(
                f"Курьер {courier_id} не найден"
            )

        if any(
            str(row.get("courier_id") or "").strip() == courier_id
            and row.get("status") == "назначена"
            for row in rows
        ):
            raise ValueError(
                f"Курьер {courier_id} уже занят"
            )

        target["courier_id"] = courier_id
        change_status(target, "назначена")

        self._write_application_rows(rows)

        return Application.from_dict(target)

    def complete_delivery(self, application_id):
        return self._change_application_status(
            application_id,
            "доставлена",
        )

    def cancel_delivery(self, application_id):
        return self._change_application_status(
            application_id,
            "отменена",
        )

    def _change_application_status(
        self,
        application_id,
        new_status,
    ):
        application_id = str(application_id or "").strip()
        rows = self._read_application_rows()

        target = next(
            (
                row for row in rows
                if str(row.get("id") or "").strip()
                == application_id
            ),
            None,
        )

        if target is None:
            raise ValueError(
                f"Заявка {application_id} не найдена"
            )

        change_status(target, new_status)

        self._write_application_rows(rows)

        return Application.from_dict(target)

    def get_overdue(self, control_date):
        return get_overdue_applications(
            self.get_all(),
            control_date,
        )