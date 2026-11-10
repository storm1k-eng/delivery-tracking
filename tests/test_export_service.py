from datetime import date

import pytest
from openpyxl import load_workbook

from src.services.export_service import ExportService


def test_export_creates_two_sheets(tmp_path):
    file_path = tmp_path / "report.xlsx"

    applications = [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": date(2026, 11, 10),
            "status": "новая",
            "courier_id": None
        }
    ]

    service = ExportService()

    service.export(
        applications,
        file_path,
        date(2026, 11, 11)
    )

    workbook = load_workbook(file_path)

    assert workbook.sheetnames == ["Данные", "Итоги"]


def test_export_requires_overwrite_confirmation(tmp_path):
    file_path = tmp_path / "report.xlsx"
    file_path.write_text("existing")

    service = ExportService()

    with pytest.raises(FileExistsError):
        service.export(
            [],
            file_path,
            date(2026, 11, 11)
        )