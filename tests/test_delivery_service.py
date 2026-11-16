import pytest

from src.models.application import Application
from src.services.delivery_service import (
    APPLICATION_HEADERS,
    COURIER_HEADERS,
    DeliveryService,
)
from src.storage.csv_storage import CSVStorage


def make_service(tmp_path):
    applications = tmp_path / "applications.csv"
    couriers = tmp_path / "couriers.csv"

    CSVStorage.write_rows(
        couriers,
        [{"id": "C1", "name": "Курьер 1"}],
        COURIER_HEADERS,
    )

    CSVStorage.write_rows(
        applications,
        [],
        APPLICATION_HEADERS,
    )

    return DeliveryService(
        applications,
        couriers,
    ), applications, couriers


def read_applications(path):
    return CSVStorage.read_rows(
        path,
        APPLICATION_HEADERS,
    )


def test_register_application(tmp_path):
    service, path, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-12")
    )

    saved = read_applications(path)[0]

    assert saved["status"] == "новая"
    assert saved["courier_id"] == ""


@pytest.mark.parametrize(
    "deadline",
    ["2026-02-30", "не дата", ""],
)
def test_invalid_date_is_rejected(tmp_path, deadline):
    service, path, _ = make_service(tmp_path)
    before = path.read_bytes()

    with pytest.raises(ValueError):
        Application("A1", "Иван", "Адрес", deadline)

    assert path.read_bytes() == before
    assert read_applications(path) == []


def test_none_values_are_rejected():
    with pytest.raises(ValueError):
        Application(None, "Иван", "Адрес", "2026-11-12")

    with pytest.raises(ValueError):
        Application("A1", None, "Адрес", "2026-11-12")

    with pytest.raises(ValueError):
        Application("A1", "Иван", None, "2026-11-12")


def test_registration_rejects_wrong_initial_state(tmp_path):
    service, path, _ = make_service(tmp_path)

    application = Application(
        "A1",
        "Иван",
        "Адрес",
        "2026-11-12",
        status="назначена",
        courier_id="C1",
    )

    with pytest.raises(ValueError):
        service.register_application(application)

    assert read_applications(path) == []


def test_duplicate_application_is_rejected(tmp_path):
    service, path, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-12")
    )

    before = path.read_bytes()

    with pytest.raises(ValueError):
        service.register_application(
            Application("A1", "Пётр", "Другой адрес", "2026-11-13")
        )

    assert path.read_bytes() == before


def test_busy_courier_cannot_be_assigned(tmp_path):
    service, path, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес 1", "2026-11-12")
    )
    service.register_application(
        Application("A2", "Пётр", "Адрес 2", "2026-11-13")
    )

    service.assign_courier("A1", "C1")
    before = path.read_bytes()

    with pytest.raises(ValueError):
        service.assign_courier("A2", "C1")

    assert path.read_bytes() == before


def test_completion_releases_courier_and_keeps_history(tmp_path):
    service, path, couriers = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес 1", "2026-11-12")
    )
    service.register_application(
        Application("A2", "Пётр", "Адрес 2", "2026-11-13")
    )

    service.assign_courier("A1", "C1")
    service.complete_delivery("A1")

    restarted = DeliveryService(path, couriers)

    assert restarted.is_courier_available("C1") is True
    assert restarted.get_by_id("A1").courier_id == "C1"

    restarted.assign_courier("A2", "C1")


def test_cancel_releases_courier_and_keeps_history(tmp_path):
    service, _, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-12")
    )
    service.assign_courier("A1", "C1")

    cancelled = service.cancel_delivery("A1")

    assert cancelled.status == "отменена"
    assert cancelled.courier_id == "C1"
    assert service.is_courier_available("C1") is True


def test_final_status_cannot_be_changed_again(tmp_path):
    service, path, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-12")
    )
    service.assign_courier("A1", "C1")
    service.complete_delivery("A1")

    before = path.read_bytes()

    with pytest.raises(ValueError):
        service.cancel_delivery("A1")

    assert path.read_bytes() == before


def test_overdue_only_for_active_statuses(tmp_path):
    service, _, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-10")
    )
    service.register_application(
        Application("A2", "Пётр", "Адрес", "2026-11-12")
    )
    service.register_application(
        Application("A3", "Сидор", "Адрес", "2026-11-09")
    )

    service.assign_courier("A3", "C1")
    service.cancel_delivery("A3")

    overdue = service.get_overdue("2026-11-11")

    assert [app.id for app in overdue] == ["A1"]


def test_application_round_trip():
    application = Application(
        "A1",
        "Иван",
        "Адрес",
        "2026-11-12",
        status="доставлена",
        courier_id="C1",
    )

    restored = Application.from_dict(application.to_dict())

    assert restored.status == "доставлена"
    assert restored.courier_id == "C1"


def test_overdue_after_restart(tmp_path):
    service, path, couriers = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-10")
    )
    service.register_application(
        Application("A2", "Пётр", "Адрес", "2026-11-12")
    )

    restarted = DeliveryService(path, couriers)

    overdue = restarted.get_overdue("2026-11-11")

    assert [app.id for app in overdue] == ["A1"]

def test_unknown_courier_cannot_be_assigned(tmp_path):
    service, path, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-12")
    )

    before = path.read_bytes()

    with pytest.raises(ValueError):
        service.assign_courier("A1", "C99")

    assert path.read_bytes() == before


def test_cancelled_application_is_not_overdue(tmp_path):
    service, _, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-09")
    )

    service.cancel_delivery("A1")

    assert service.get_overdue("2026-11-12") == []


def test_deadline_equal_to_control_date_is_not_overdue(tmp_path):
    service, _, _ = make_service(tmp_path)

    service.register_application(
        Application("A1", "Иван", "Адрес", "2026-11-12")
    )

    assert service.get_overdue("2026-11-12") == []