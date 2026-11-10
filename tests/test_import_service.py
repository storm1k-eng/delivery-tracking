from dataclasses import dataclass
from datetime import date

from src.services.import_service import ImportService


@dataclass
class TestApplication:
    id: str
    recipient_name: str
    address: str
    deadline: date
    status: str
    courier_id: str | None


def test_successful_import(tmp_path):
    file_path = tmp_path / "applications.csv"

    file_path.write_text(
        "id,recipient_name,address,deadline\n"
        "1,Иван,Москва,2026-11-15\n",
        encoding="utf-8"
    )

    service = ImportService(TestApplication)
    result = service.import_file(file_path)

    assert result.success is True
    assert result.imported_count == 1
    assert result.applications[0].status == "новая"


def test_import_rejects_duplicate(tmp_path):
    file_path = tmp_path / "applications.csv"

    file_path.write_text(
        "id,recipient_name,address,deadline\n"
        "1,Иван,Москва,2026-11-15\n"
        "1,Пётр,Казань,2026-11-16\n",
        encoding="utf-8"
    )

    service = ImportService(TestApplication)
    result = service.import_file(file_path)

    assert result.success is False
    assert result.applications == []
    assert len(result.errors) == 1


def test_import_rejects_invalid_date(tmp_path):
    file_path = tmp_path / "applications.csv"

    file_path.write_text(
        "id,recipient_name,address,deadline\n"
        "1,Иван,Москва,2026-15-40\n",
        encoding="utf-8"
    )

    service = ImportService(TestApplication)
    result = service.import_file(file_path)

    assert result.success is False
    assert result.applications == []