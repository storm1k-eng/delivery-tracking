import csv

from src.services.import_service import (
    ImportService,
    APPLICATION_HEADERS,
)


IMPORT_HEADERS = [
    "id",
    "recipient_name",
    "address",
    "deadline",
]


def create_import_file(path, rows, headers=None):
    headers = headers or IMPORT_HEADERS

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def read_applications(path):
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_successful_import(tmp_path):
    applications_path = tmp_path / "applications.csv"
    import_path = tmp_path / "import.csv"

    create_import_file(import_path, [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-15",
        },
        {
            "id": "2",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "2026-11-16",
        },
    ])

    service = ImportService(applications_path)

    result = service.import_file(import_path)

    assert result.success is True
    assert result.imported_count == 2
    assert result.errors == []

    rows = read_applications(applications_path)

    assert len(rows) == 2
    assert rows[0]["status"] == "новая"
    assert rows[0]["courier_id"] == ""


def test_import_rejects_invalid_date_without_saving(tmp_path):
    applications_path = tmp_path / "applications.csv"
    import_path = tmp_path / "import.csv"

    create_import_file(import_path, [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-15",
        },
        {
            "id": "2",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "неверная дата",
        },
    ])

    service = ImportService(applications_path)

    result = service.import_file(import_path)

    assert result.success is False
    assert result.imported_count == 0
    assert any("Строка 3" in error for error in result.errors)
    assert not applications_path.exists()


def test_import_rejects_duplicate_ids_inside_file(tmp_path):
    applications_path = tmp_path / "applications.csv"
    import_path = tmp_path / "import.csv"

    create_import_file(import_path, [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-15",
        },
        {
            "id": "1",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "2026-11-16",
        },
    ])

    result = ImportService(applications_path).import_file(import_path)

    assert result.success is False
    assert result.imported_count == 0
    assert not applications_path.exists()


def test_import_rejects_duplicate_id_in_database(tmp_path):
    applications_path = tmp_path / "applications.csv"
    import_path = tmp_path / "import.csv"

    service = ImportService(applications_path)

    service.storage.write_rows(
        applications_path,
        [{
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-15",
            "status": "новая",
            "courier_id": "",
        }],
        APPLICATION_HEADERS,
    )

    create_import_file(import_path, [
        {
            "id": "1",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "2026-11-16",
        }
    ])

    result = service.import_file(import_path)

    assert result.success is False
    assert result.imported_count == 0

    rows = read_applications(applications_path)

    assert len(rows) == 1
    assert rows[0]["recipient_name"] == "Иван"


def test_import_rejects_wrong_headers(tmp_path):
    applications_path = tmp_path / "applications.csv"
    import_path = tmp_path / "import.csv"

    create_import_file(
        import_path,
        [{
            "id": "1",
            "name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-15",
        }],
        headers=["id", "name", "address", "deadline"],
    )

    result = ImportService(applications_path).import_file(import_path)

    assert result.success is False
    assert result.imported_count == 0
    assert not applications_path.exists()


def test_import_preserves_existing_applications(tmp_path):
    applications_path = tmp_path / "applications.csv"
    import_path = tmp_path / "import.csv"

    service = ImportService(applications_path)

    service.storage.write_rows(
        applications_path,
        [{
            "id": "10",
            "recipient_name": "Старый клиент",
            "address": "Москва",
            "deadline": "2026-11-15",
            "status": "доставлена",
            "courier_id": "5",
        }],
        APPLICATION_HEADERS,
    )

    create_import_file(import_path, [
        {
            "id": "11",
            "recipient_name": "Новый клиент",
            "address": "Казань",
            "deadline": "2026-11-16",
        }
    ])

    result = service.import_file(import_path)

    assert result.success is True

    rows = read_applications(applications_path)

    assert len(rows) == 2
    assert rows[0]["id"] == "10"
    assert rows[1]["id"] == "11"