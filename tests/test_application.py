import pytest

from src.models.application import Application


def test_application_creation():
    application = Application(
        id="1",
        recipient_name="Иван",
        address="Москва, улица Ленина, 10",
        deadline="2026-11-15",
    )

    assert application.id == "1"
    assert application.recipient_name == "Иван"
    assert application.address == "Москва, улица Ленина, 10"
    assert application.status == "новая"
    assert application.courier_id == ""


def test_application_strips_whitespace():
    application = Application(
        id=" 1 ",
        recipient_name=" Иван ",
        address=" Москва ",
        deadline="2026-11-15",
    )

    assert application.id == "1"
    assert application.recipient_name == "Иван"
    assert application.address == "Москва"


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", None),
        ("recipient_name", None),
        ("address", None),
        ("id", ""),
        ("recipient_name", ""),
        ("address", ""),
    ],
)
def test_application_rejects_empty_required_fields(field, value):
    data = {
        "id": "1",
        "recipient_name": "Иван",
        "address": "Москва",
        "deadline": "2026-11-15",
    }
    data[field] = value

    with pytest.raises(ValueError):
        Application(**data)


def test_application_rejects_invalid_date():
    with pytest.raises(ValueError):
        Application(
            id="1",
            recipient_name="Иван",
            address="Москва",
            deadline="неверная дата",
        )


def test_application_rejects_invalid_status():
    with pytest.raises(ValueError):
        Application(
            id="1",
            recipient_name="Иван",
            address="Москва",
            deadline="2026-11-15",
            status="неизвестный статус",
        )


def test_application_rejects_none_as_courier_id():
    with pytest.raises(ValueError):
        Application(
            id="1",
            recipient_name="Иван",
            address="Москва",
            deadline="2026-11-15",
            courier_id=None,
        )


def test_application_to_dict():
    application = Application(
        id="1",
        recipient_name="Иван",
        address="Москва",
        deadline="2026-11-15",
    )

    result = application.to_dict()

    assert result["id"] == "1"
    assert result["recipient_name"] == "Иван"
    assert result["address"] == "Москва"
    assert result["deadline"] == "2026-11-15"
    assert result["status"] == "новая"
    assert result["courier_id"] == ""


def test_application_from_dict():
    data = {
        "id": "1",
        "recipient_name": "Иван",
        "address": "Москва",
        "deadline": "2026-11-15",
        "status": "новая",
        "courier_id": "",
    }

    application = Application.from_dict(data)

    assert application.id == "1"
    assert application.recipient_name == "Иван"
    assert application.status == "новая"


def test_application_round_trip():
    original = Application(
        id="1",
        recipient_name="Иван",
        address="Москва",
        deadline="2026-11-15",
    )

    restored = Application.from_dict(original.to_dict())

    assert restored.to_dict() == original.to_dict()