from pathlib import Path

from src.models.courier import Courier
from src.storage.csv_storage import CSVStorage


COURIER_HEADERS = ["id", "name"]

APPLICATION_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
    "status",
    "courier_id",
]


class CourierService:
    def __init__(
        self,
        couriers_path,
        applications_path,
        storage=None,
    ):
        self.couriers_path = Path(couriers_path)
        self.applications_path = Path(applications_path)
        self.storage = storage or CSVStorage()

    def get_all(self):
        rows = self.storage.read_rows(
            self.couriers_path,
            COURIER_HEADERS,
        )
        return [Courier.from_dict(row) for row in rows]

    def get_by_id(self, courier_id):
        courier_id = str(courier_id).strip()

        for courier in self.get_all():
            if courier.id == courier_id:
                return courier

        return None

    def register_courier(self, courier):
        if isinstance(courier, dict):
            courier = Courier.from_dict(courier)

        if not isinstance(courier, Courier):
            raise TypeError("Ожидается объект Courier или словарь")

        rows = self.storage.read_rows(
            self.couriers_path,
            COURIER_HEADERS,
        )

        if any(row.get("id") == courier.id for row in rows):
            raise ValueError("Курьер с таким ID уже существует")

        rows.append(courier.to_dict())

        self.storage.write_rows(
            self.couriers_path,
            rows,
            COURIER_HEADERS,
        )

        return courier

    def is_available(self, courier_id):
        courier_id = str(courier_id or "").strip()

        if not courier_id:
            return False

        if self.get_by_id(courier_id) is None:
            return False

        applications = self.storage.read_rows(
            self.applications_path,
            APPLICATION_HEADERS,
        )

        for application in applications:
            if (
                application.get("courier_id") == courier_id
                and application.get("status") == "назначена"
            ):
                return False

        return True