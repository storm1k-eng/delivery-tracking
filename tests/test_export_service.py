import pytest
from openpyxl import load_workbook

from src.services.export_service import ExportService


def test_export_creates_two_sheets(tmp_path):
    output = tmp_path / "report.xlsx"

    applications = [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-10",
            "status": "новая",
            "courier_id": "",
        }
    ]

    ExportService.export_to_xlsx(
        applications,
        output,
        "2026-11-11",
    )

    workbook = load_workbook(output)

    assert workbook.sheetnames == ["Данные", "Итоги"]

    workbook.close()


def test_export_counts_statuses_and_overdue(tmp_path):
    output = tmp_path / "report.xlsx"

    applications = [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-10",
            "status": "новая",
            "courier_id": "",
        },
        {
            "id": "2",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "2026-11-15",
            "status": "назначена",
            "courier_id": "1",
        },
        {
            "id": "3",
            "recipient_name": "Анна",
            "address": "Тула",
            "deadline": "2026-11-10",
            "status": "доставлена",
            "courier_id": "2",
        },
        {
            "id": "4",
            "recipient_name": "Олег",
            "address": "Самара",
            "deadline": "2026-11-10",
            "status": "отменена",
            "courier_id": "",
        },
    ]

    ExportService.export_to_xlsx(
        applications,
        output,
        "2026-11-11",
    )

    workbook = load_workbook(output)
    sheet = workbook["Итоги"]

    summary = {
        sheet.cell(row=row, column=1).value:
        sheet.cell(row=row, column=2).value
        for row in range(2, sheet.max_row + 1)
    }

    assert summary["новая"] == 1
    assert summary["назначена"] == 1
    assert summary["доставлена"] == 1
    assert summary["отменена"] == 1
    assert summary["Просроченные заявки"] == 1
    assert summary["Всего заявок"] == 4

    workbook.close()


def test_export_empty_selection(tmp_path):
    output = tmp_path / "empty.xlsx"

    ExportService.export_to_xlsx(
        [],
        output,
        "2026-11-11",
    )

    workbook = load_workbook(output)

    assert workbook["Данные"].max_row == 1

    summary = workbook["Итоги"]

    assert summary["B2"].value == 0
    assert summary["B3"].value == 0
    assert summary["B4"].value == 0
    assert summary["B5"].value == 0
    assert summary["B6"].value == 0
    assert summary["B7"].value == 0

    workbook.close()


def test_export_does_not_overwrite_without_confirmation(tmp_path):
    output = tmp_path / "report.xlsx"
    output.write_text("Существующий файл", encoding="utf-8")

    with pytest.raises(FileExistsError):
        ExportService.export_to_xlsx(
            [],
            output,
            "2026-11-11",
        )

    assert output.read_text(encoding="utf-8") == "Существующий файл"


def test_export_overwrites_with_confirmation(tmp_path):
    output = tmp_path / "report.xlsx"
    output.write_text("Старый файл", encoding="utf-8")

    ExportService.export_to_xlsx(
        [],
        output,
        "2026-11-11",
        overwrite=True,
    )

    workbook = load_workbook(output)

    assert workbook.sheetnames == ["Данные", "Итоги"]

    workbook.close()


def test_export_uses_only_passed_selection(tmp_path):
    output = tmp_path / "filtered.xlsx"

    selected = [
        {
            "id": "2",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "2026-11-15",
            "status": "новая",
            "courier_id": "",
        }
    ]

    ExportService.export_to_xlsx(
        selected,
        output,
        "2026-11-11",
    )

    workbook = load_workbook(output)
    sheet = workbook["Данные"]

    assert sheet.max_row == 2
    assert sheet["A2"].value == "2"

    workbook.close()

def test_export_overdue_matches(tmp_path):
    output = tmp_path / "overdue_rules.xlsx"

    applications = [
        {
            "id": "1",
            "recipient_name": "Иван",
            "address": "Москва",
            "deadline": "2026-11-11",
            "status": "назначена",
            "courier_id": "1",
        },
        {
            "id": "2",
            "recipient_name": "Пётр",
            "address": "Казань",
            "deadline": "2026-11-12",
            "status": "назначена",
            "courier_id": "2",
        },
        {
            "id": "3",
            "recipient_name": "Анна",
            "address": "Тула",
            "deadline": "2026-11-10",
            "status": "отменена",
            "courier_id": "",
        },
    ]

    ExportService.export_to_xlsx(
        applications,
        output,
        "2026-11-12",
    )

    workbook = load_workbook(output)
    sheet = workbook["Данные"]

    assert sheet["G2"].value == "Да"
    assert sheet["G3"].value == "Нет"
    assert sheet["G4"].value == "Нет"

    workbook.close()