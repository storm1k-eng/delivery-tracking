import pytest

from src.services.delivery_service import DeliveryService
from src.storage.csv_storage import CSVStorage


def setup_storage(monkeypatch):
    applications = [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Улица Ленина, 10",
            "deadline": "2026-11-10",
            "status": "новая",
            "courier_id": "",
        }
    ]

    couriers = [
        {"id": "10", "name": "Алексей"},
        {"id": "20", "name": "Пётр"},
    ]

    def read_rows(path, headers):
        if "applications" in str(path):
            return [row.copy() for row in applications]
        return [row.copy() for row in couriers]

    def write_rows(path, rows, headers):
        applications.clear()
        applications.extend(row.copy() for row in rows)

    monkeypatch.setattr(CSVStorage, "read_rows", staticmethod(read_rows))
    monkeypatch.setattr(CSVStorage, "write_rows", staticmethod(write_rows))

    return applications


def create_service():
    return DeliveryService("applications.csv", "couriers.csv")


def test_assign_courier(monkeypatch):
    setup_storage(monkeypatch)
    service = create_service()

    result = service.assign_courier("1", "10")

    assert result["status"] == "назначена"
    assert result["courier_id"] == "10"


def test_unknown_application(monkeypatch):
    setup_storage(monkeypatch)
    service = create_service()

    with pytest.raises(ValueError):
        service.assign_courier("999", "10")


def test_unknown_courier(monkeypatch):
    setup_storage(monkeypatch)
    service = create_service()

    with pytest.raises(ValueError):
        service.assign_courier("1", "999")


def test_complete_delivery(monkeypatch):
    applications = setup_storage(monkeypatch)
    applications[0]["status"] = "назначена"
    applications[0]["courier_id"] = "10"

    service = create_service()
    result = service.complete_delivery("1")

    assert result["status"] == "доставлена"


def test_cancel_delivery(monkeypatch):
    setup_storage(monkeypatch)
    service = create_service()

    result = service.cancel_delivery("1")

    assert result["status"] == "отменена"