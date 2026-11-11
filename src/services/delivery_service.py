from src.models.application import Application
from src.storage.csv_storage import CSVStorage
from src.core.status_manager import change_status
from src.core.overdue_manager import get_overdue_applications


APPLICATION_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
    "status",
    "courier_id"
]

COURIER_HEADERS = ["id", "name", "status"]


class DeliveryService:
    def __init__(self, applications_path, couriers_path):
        self.applications_path = applications_path
        self.couriers_path = couriers_path

    def _load_applications(self):
        return CSVStorage.read_rows(
            self.applications_path,
            APPLICATION_HEADERS
        )

    def _load_couriers(self):
        return CSVStorage.read_rows(
            self.couriers_path,
            COURIER_HEADERS
        )

    def _save_applications(self, applications):
        CSVStorage.write_rows(
            self.applications_path,
            applications,
            APPLICATION_HEADERS
        )

    def get_all(self):
        return self._load_applications()

    def get_by_id(self, application_id):
        for application in self._load_applications():
            if application["id"] == str(application_id):
                return application

        raise ValueError("Заявка не найдена")

    def register_application(
        self,
        application_id,
        recipient_name,
        address,
        deadline
    ):
        applications = self._load_applications()

        if any(
            item["id"] == str(application_id)
            for item in applications
        ):
            raise ValueError("Заявка с таким номером уже существует")

        application = Application(
            id=application_id,
            recipient_name=recipient_name,
            address=address,
            deadline=deadline
        )

        applications.append(application.to_dict())
        self._save_applications(applications)

        return application

    def is_courier_available(self, courier_id):
        couriers = self._load_couriers()
        applications = self._load_applications()

        courier = next(
            (
                item for item in couriers
                if item["id"] == str(courier_id)
            ),
            None
        )

        if courier is None:
            return False

        if courier.get("status", "доступен") != "доступен":
            return False

        return not any(
            item["courier_id"] == str(courier_id)
            and item["status"] == "назначена"
            for item in applications
        )

    def assign_courier(self, application_id, courier_id):
        applications = self._load_applications()

        application = next(
            (
                item for item in applications
                if item["id"] == str(application_id)
            ),
            None
        )

        if application is None:
            raise ValueError("Заявка не найдена")

        if application["status"] != "новая":
            raise ValueError("Нельзя назначить курьера этой заявке")

        if not self.is_courier_available(courier_id):
            raise ValueError("Курьер недоступен")

        application["courier_id"] = str(courier_id)
        change_status(application, "назначена")

        self._save_applications(applications)

        return application

    def complete_delivery(self, application_id):
        applications = self._load_applications()

        application = next(
            (
                item for item in applications
                if item["id"] == str(application_id)
            ),
            None
        )

        if application is None:
            raise ValueError("Заявка не найдена")

        change_status(application, "доставлена")
        self._save_applications(applications)

        return application

    def cancel_delivery(self, application_id):
        applications = self._load_applications()

        application = next(
            (
                item for item in applications
                if item["id"] == str(application_id)
            ),
            None
        )

        if application is None:
            raise ValueError("Заявка не найдена")

        change_status(application, "отменена")
        self._save_applications(applications)

        return application

    def get_overdue(self, control_date=None):
        return get_overdue_applications(
            self._load_applications(),
            control_date
        )