import pytest

from src.models.courier import Courier


def test_create_courier():
    courier = Courier(
        id="1",
        name="Иван",
    )

    assert courier.id == "1"
    assert courier.name == "Иван"


def test_courier_strips_whitespace():
    courier = Courier(
        id=" 1 ",
        name=" Иван ",
    )

    assert courier.id == "1"
    assert courier.name == "Иван"


@pytest.mark.parametrize(
    "courier_id,name",
    [
        ("", "Иван"),
        ("1", ""),
        (None, "Иван"),
        ("1", None),
        ("   ", "Иван"),
        ("1", "   "),
    ],
)
def test_courier_rejects_empty_fields(courier_id, name):
    with pytest.raises(ValueError):
        Courier(
            id=courier_id,
            name=name,
        )


def test_courier_to_dict():
    courier = Courier(
        id="1",
        name="Иван",
    )

    result = courier.to_dict()

    assert result == {
        "id": "1",
        "name": "Иван",
    }


def test_courier_from_dict():
    data = {
        "id": "1",
        "name": "Иван",
    }

    courier = Courier.from_dict(data)

    assert courier.id == "1"
    assert courier.name == "Иван"


def test_courier_round_trip():
    original = Courier(
        id="1",
        name="Иван",
    )

    restored = Courier.from_dict(original.to_dict())

    assert restored == original