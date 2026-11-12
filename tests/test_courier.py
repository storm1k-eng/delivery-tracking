import pytest

from src.models.courier import Courier
from src.services.courier_service import CourierService


def test_create_courier():
    courier = Courier("1", "Иван Иванов")

    assert courier.id == "1"
    assert courier.name == "Иван Иванов"


def test_empty_courier_id():
    with pytest.raises(ValueError):
        Courier("", "Иван Иванов")


def test_empty_courier_name():
    with pytest.raises(ValueError):
        Courier("1", "")


def test_register_first_courier(tmp_path):
    service = CourierService(
        tmp_path / "couriers.csv",
        tmp_path / "applications.csv"
    )

    courier = service.register_courier(Courier("1", "Иван Иванов"))

    assert courier.id == "1"
    assert len(service.get_all()) == 1


def test_duplicate_courier_rejected(tmp_path):
    service = CourierService(
        tmp_path / "couriers.csv",
        tmp_path / "applications.csv"
    )

    service.register_courier(Courier("1", "Иван Иванов"))

    with pytest.raises(ValueError):
        service.register_courier(Courier("1", "Пётр Петров"))

    assert len(service.get_all()) == 1


def test_busy_courier_is_unavailable(tmp_path):
    service = CourierService(
        tmp_path / "couriers.csv",
        tmp_path / "applications.csv"
    )

    service.register_courier(Courier("1", "Иван Иванов"))

    from src.storage.csv_storage import CSVStorage

    CSVStorage.write_rows(
        tmp_path / "applications.csv",
        [{
            "id": "10",
            "recipient_name": "Алексей",
            "address": "Улица Ленина, 10",
            "deadline": "2099-12-31",
            "status": "назначена",
            "courier_id": "1"
        }],
        [
            "id",
            "recipient_name",
            "address",
            "deadline",
            "status",
            "courier_id"
        ]
    )

    assert service.is_available("1") is False


def test_completed_courier_is_available_again(tmp_path):
    service = CourierService(
        tmp_path / "couriers.csv",
        tmp_path / "applications.csv"
    )

    service.register_courier(Courier("1", "Иван Иванов"))

    from src.storage.csv_storage import CSVStorage

    CSVStorage.write_rows(
        tmp_path / "applications.csv",
        [{
            "id": "10",
            "recipient_name": "Алексей",
            "address": "Улица Ленина, 10",
            "deadline": "2099-12-31",
            "status": "доставлена",
            "courier_id": "1"
        }],
        [
            "id",
            "recipient_name",
            "address",
            "deadline",
            "status",
            "courier_id"
        ]
    )

    assert service.is_available("1") is True