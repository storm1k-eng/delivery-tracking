from src.core.status_manager import change_status
from src.core.overdue_manager import get_overdue_applications
from src.storage.csv_storage import CSVStorage


class DeliveryService:
    APPLICATION_HEADERS = [
        "id",
        "recipient_name",
        "address",
        "deadline",
        "status",
        "courier_id",
    ]

    COURIER_HEADERS = ["id", "name"]

    def __init__(self, applications_path, couriers_path):
        self.applications_path = applications_path
        self.couriers_path = couriers_path

    def _load_applications(self):
        return CSVStorage.read_rows(
            self.applications_path,
            self.APPLICATION_HEADERS
        )

    def _load_couriers(self):
        return CSVStorage.read_rows(
            self.couriers_path,
            self.COURIER_HEADERS
        )

    def _save_applications(self, applications):
        CSVStorage.write_rows(
            self.applications_path,
            applications,
            self.APPLICATION_HEADERS
        )

    def get_all(self):
        return self._load_applications()

    def get_by_id(self, application_id):
        for application in self._load_applications():
            if str(application["id"]) == str(application_id):
                return application

        raise ValueError("Заявка не найдена")

    def assign_courier(self, application_id, courier_id):
        applications = self._load_applications()
        couriers = self._load_couriers()

        application = next(
            (
                item for item in applications
                if str(item["id"]) == str(application_id)
            ),
            None
        )

        if application is None:
            raise ValueError("Заявка не найдена")

        if application["status"] != "новая":
            raise ValueError("Назначить курьера можно только на новую заявку")

        courier = next(
            (
                item for item in couriers
                if str(item["id"]) == str(courier_id)
            ),
            None
        )

        if courier is None:
            raise ValueError("Курьер не найден")

        for item in applications:
            if (
                str(item.get("courier_id", "")) == str(courier_id)
                and item["status"] == "назначена"
            ):
                raise ValueError("Курьер уже занят")

        application["courier_id"] = str(courier_id)
        change_status(application, "назначена")

        self._save_applications(applications)

        return application

    def complete_delivery(self, application_id):
        applications = self._load_applications()
        application = self._find_application(applications, application_id)

        change_status(application, "доставлена")
        self._save_applications(applications)

        return application

    def cancel_delivery(self, application_id):
        applications = self._load_applications()
        application = self._find_application(applications, application_id)

        change_status(application, "отменена")
        self._save_applications(applications)

        return application

    def get_overdue(self, control_date=None):
        applications = self._load_applications()

        return get_overdue_applications(
            applications,
            control_date
        )

    @staticmethod
    def _find_application(applications, application_id):
        for application in applications:
            if str(application["id"]) == str(application_id):
                return application

        raise ValueError("Заявка не найдена")