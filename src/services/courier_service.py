from src.models.courier import Courier
from src.storage.csv_storage import CSVStorage


class CourierService:
    HEADERS = ["id", "name"]

    def __init__(self, file_path):
        self.file_path = file_path

    def get_all(self):
        rows = CSVStorage.read_rows(
            self.file_path,
            self.HEADERS
        )

        return [
            Courier(
                id=row["id"],
                name=row["name"]
            )
            for row in rows
        ]

    def register(self, courier):
        if not isinstance(courier, Courier):
            raise TypeError("Ожидается объект Courier")

        couriers = self.get_all()

        if any(item.id == courier.id for item in couriers):
            raise ValueError("Курьер с таким ID уже существует")

        rows = [
            {"id": item.id, "name": item.name}
            for item in couriers
        ]

        rows.append({
            "id": courier.id,
            "name": courier.name
        })

        CSVStorage.write_rows(
            self.file_path,
            rows,
            self.HEADERS
        )

    def get_by_id(self, courier_id):
        for courier in self.get_all():
            if courier.id == str(courier_id):
                return courier

        return None

    @staticmethod
    def is_available(courier_id, applications):
        for application in applications:
            if (
                str(application.courier_id) == str(courier_id)
                and application.status == "назначена"
            ):
                return False

        return True

    @staticmethod
    def get_available_couriers(couriers, applications):
        return [
            courier
            for courier in couriers
            if CourierService.is_available(
                courier.id,
                applications
            )
        ]