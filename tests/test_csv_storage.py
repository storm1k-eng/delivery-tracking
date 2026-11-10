import pytest

from src.storage.csv_storage import CSVStorage


def test_write_and_read(tmp_path):
    file_path = tmp_path / "test.csv"

    rows = [
        {"id": "1", "name": "Иван"}
    ]

    headers = ["id", "name"]

    CSVStorage.write_rows(file_path, rows, headers)

    result = CSVStorage.read_rows(file_path, headers)

    assert result == rows


def test_file_not_found(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        CSVStorage.read_rows(file_path)


def test_wrong_headers(tmp_path):
    file_path = tmp_path / "test.csv"

    CSVStorage.write_rows(
        file_path,
        [{"id": "1", "name": "Иван"}],
        ["id", "name"]
    )

    with pytest.raises(ValueError):
        CSVStorage.read_rows(
            file_path,
            ["id", "recipient_name"]
        )