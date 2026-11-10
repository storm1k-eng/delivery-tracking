import pytest

from src.models.courier import Courier
from src.services.courier_service import CourierService


def test_create_courier():
    courier = Courier("1", "Иван")

    assert courier.id == "1"
    assert courier.name == "Иван"


def test_empty_courier_name():
    with pytest.raises(ValueError):
        Courier("1", "")


def test_duplicate_courier(tmp_path):
    file_path = tmp_path / "couriers.csv"
    service = CourierService(file_path)

    service.register(Courier("1", "Иван"))

    with pytest.raises(ValueError):
        service.register(Courier("1", "Пётр"))


def test_register_courier(tmp_path):
    file_path = tmp_path / "couriers.csv"
    service = CourierService(file_path)

    service.register(Courier("1", "Иван"))

    couriers = service.get_all()

    assert len(couriers) == 1
    assert couriers[0].name == "Иван"


def test_courier_is_available():
    class Application:
        courier_id = "1"
        status = "назначена"

    assert not CourierService.is_available(
        "1",
        [Application()]
    )