import pytest

from src.services.delivery_service import DeliveryService


class MemoryStorage:
    applications = []
    couriers = []

    @classmethod
    def read_rows(cls, path, headers):
        if path == "applications.csv":
            return [item.copy() for item in cls.applications]
        return [item.copy() for item in cls.couriers]

    @classmethod
    def write_rows(cls, path, rows, headers):
        if path == "applications.csv":
            cls.applications = [item.copy() for item in rows]


@pytest.fixture
def service(monkeypatch):
    MemoryStorage.applications = []
    MemoryStorage.couriers = [
        {"id": "1", "name": "Иван", "status": "доступен"},
        {"id": "2", "name": "Пётр", "status": "доступен"}
    ]

    monkeypatch.setattr(
        "src.services.delivery_service.CSVStorage",
        MemoryStorage
    )

    return DeliveryService("applications.csv", "couriers.csv")


def test_register_application(service):
    application = service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    assert application.id == "1"
    assert MemoryStorage.applications[0]["status"] == "новая"


def test_invalid_date_does_not_save_application(service):
    with pytest.raises(ValueError):
        service.register_application(
            "1",
            "Алексей",
            "Улица Ленина, 10",
            "неверная дата"
        )

    assert MemoryStorage.applications == []


def test_duplicate_application_is_rejected(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    with pytest.raises(ValueError):
        service.register_application(
            "1",
            "Пётр",
            "Улица Мира, 5",
            "2099-12-31"
        )

    assert len(MemoryStorage.applications) == 1


def test_assign_courier(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    application = service.assign_courier("1", "1")

    assert application["status"] == "назначена"
    assert application["courier_id"] == "1"


def test_busy_courier_cannot_be_assigned_again(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    service.register_application(
        "2",
        "Пётр",
        "Улица Мира, 5",
        "2099-12-31"
    )

    service.assign_courier("1", "1")

    with pytest.raises(ValueError):
        service.assign_courier("2", "1")

    assert MemoryStorage.applications[1]["status"] == "новая"
    assert MemoryStorage.applications[1]["courier_id"] == ""


def test_completed_courier_becomes_available(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    service.register_application(
        "2",
        "Пётр",
        "Улица Мира, 5",
        "2099-12-31"
    )

    service.assign_courier("1", "1")
    service.complete_delivery("1")

    assert service.is_courier_available("1") is True


def test_cancelled_courier_becomes_available(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    service.assign_courier("1", "1")
    service.cancel_delivery("1")

    assert service.is_courier_available("1") is True


def test_courier_id_remains_in_history_after_completion(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    service.assign_courier("1", "1")
    service.complete_delivery("1")

    assert MemoryStorage.applications[0]["courier_id"] == "1"


def test_courier_id_remains_in_history_after_cancellation(service):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    service.assign_courier("1", "1")
    service.cancel_delivery("1")

    assert MemoryStorage.applications[0]["courier_id"] == "1"


@pytest.mark.parametrize("final_status", ["доставлена", "отменена"])
def test_final_status_cannot_be_changed_again(service, final_status):
    service.register_application(
        "1",
        "Алексей",
        "Улица Ленина, 10",
        "2099-12-31"
    )

    service.assign_courier("1", "1")

    if final_status == "доставлена":
        service.complete_delivery("1")
    else:
        service.cancel_delivery("1")

    with pytest.raises(ValueError):
        service.complete_delivery("1")