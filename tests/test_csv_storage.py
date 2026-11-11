import pytest

from src.storage.csv_storage import CSVStorage


HEADERS = ["id", "name"]


def test_read_missing_file_returns_empty_list(tmp_path):
    path = tmp_path / "couriers.csv"

    result = CSVStorage.read_rows(path, HEADERS)

    assert result == []


def test_write_and_read_rows(tmp_path):
    path = tmp_path / "couriers.csv"

    rows = [
        {"id": "1", "name": "Иван"},
        {"id": "2", "name": "Пётр"},
    ]

    CSVStorage.write_rows(path, rows, HEADERS)

    result = CSVStorage.read_rows(path, HEADERS)

    assert result == rows


def test_append_rows(tmp_path):
    path = tmp_path / "couriers.csv"

    CSVStorage.write_rows(
        path,
        [{"id": "1", "name": "Иван"}],
        HEADERS,
    )

    CSVStorage.append_rows(
        path,
        [{"id": "2", "name": "Пётр"}],
        HEADERS,
    )

    result = CSVStorage.read_rows(path, HEADERS)

    assert len(result) == 2
    assert result[1]["id"] == "2"


def test_read_rejects_wrong_headers(tmp_path):
    path = tmp_path / "couriers.csv"
    path.write_text("id,full_name\n1,Иван\n", encoding="utf-8")

    with pytest.raises(ValueError):
        CSVStorage.read_rows(path, HEADERS)


def test_write_rejects_extra_fields(tmp_path):
    path = tmp_path / "couriers.csv"

    rows = [
        {
            "id": "1",
            "name": "Иван",
            "phone": "123",
        }
    ]

    with pytest.raises(ValueError):
        CSVStorage.write_rows(path, rows, HEADERS)