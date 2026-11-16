import pytest

from src.models.application import Application


def create_application(**kwargs):
    data = {
        "id": "1",
        "recipient_name": "Иван",
        "address": "Москва",
        "deadline": "2026-11-15",
    }
    data.update(kwargs)

    return Application(**data)


def test_application_creation():
    application = create_application()

    assert application.id == "1"
    assert application.recipient_name == "Иван"
    assert application.address == "Москва"
    assert application.status == "новая"
    assert application.courier_id == ""


@pytest.mark.parametrize(
    "field",
    ["id", "recipient_name", "address"],
)
def test_application_rejects_none_required_fields(field):
    with pytest.raises(ValueError):
        create_application(**{field: None})


@pytest.mark.parametrize(
    "field",
    ["id", "recipient_name", "address"],
)
def test_application_rejects_empty_required_fields(field):
    with pytest.raises(ValueError):
        create_application(**{field: ""})


def test_application_none_courier_id_becomes_empty_string():
    application = create_application(courier_id=None)

    assert application.courier_id == ""


def test_application_empty_courier_id_is_allowed():
    application = create_application(courier_id="")

    assert application.courier_id == ""


def test_assigned_application_requires_courier():
    with pytest.raises(ValueError):
        create_application(
            status="назначена",
            courier_id=None,
        )


def test_application_with_courier():
    application = create_application(
        status="назначена",
        courier_id="5",
    )

    assert application.courier_id == "5"


def test_application_to_dict():
    application = create_application()

    result = application.to_dict()

    assert result["id"] == "1"
    assert result["recipient_name"] == "Иван"
    assert result["address"] == "Москва"
    assert result["deadline"] == "2026-11-15"
    assert result["status"] == "новая"
    assert result["courier_id"] == ""


def test_application_from_dict():
    application = Application.from_dict({
        "id": "1",
        "recipient_name": "Иван",
        "address": "Москва",
        "deadline": "2026-11-15",
    })

    assert application.id == "1"
    assert application.status == "новая"
    assert application.courier_id == ""


def test_application_rejects_invalid_date():
    with pytest.raises((ValueError, TypeError)):
        create_application(deadline="неверная дата")

def test_application_rejects_invalid_status():
    with pytest.raises(ValueError):
        create_application(status="в пути")