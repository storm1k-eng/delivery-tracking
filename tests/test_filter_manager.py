import pytest
from openpyxl import load_workbook

from src.core.filter_manager import filter_applications
from src.models.application import Application
from src.services.delivery_service import (
    APPLICATION_HEADERS,
    COURIER_HEADERS,
    DeliveryService,
)
from src.services.export_service import ExportService
from src.storage.csv_storage import CSVStorage


def sample():
    return [
        Application(
            "A2",
            "Пётр",
            "Казань",
            "2026-11-12",
            status="отменена",
            courier_id="C1",
        ),
        Application(
            "A1",
            "Иван",
            "Москва",
            "2026-11-10",
            status="назначена",
            courier_id="C1",
        ),
        Application(
            "A3",
            "Анна",
            "Тула",
            "2026-11-10",
        ),
    ]


def test_filter_by_status_and_courier_together():
    result = filter_applications(
        sample(),
        "назначена",
        "C1",
        ["C1"],
    )

    assert [item.id for item in result] == ["A1"]


def test_courier_filter_keeps_cancelled_history():
    result = filter_applications(
        sample(),
        courier_id="C1",
        known_courier_ids=["C1"],
    )

    assert [item.id for item in result] == ["A1", "A2"]


def test_filter_sorting_by_deadline_then_id():
    result = filter_applications(
        sample(),
        known_courier_ids=["C1"],
    )

    assert [item.id for item in result] == ["A1", "A3", "A2"]


def test_invalid_status_is_rejected():
    with pytest.raises(ValueError):
        filter_applications(
            sample(),
            "в пути",
            known_courier_ids=["C1"],
        )


def test_unknown_courier_is_rejected():
    with pytest.raises(ValueError):
        filter_applications(
            sample(),
            courier_id="C9",
            known_courier_ids=["C1"],
        )


def test_filter_and_export_use_same_selection(tmp_path):
    applications_path = tmp_path / "applications.csv"
    couriers_path = tmp_path / "couriers.csv"

    CSVStorage.write_rows(
        applications_path,
        [],
        APPLICATION_HEADERS,
    )

    CSVStorage.write_rows(
        couriers_path,
        [{"id": "C1", "name": "Курьер"}],
        COURIER_HEADERS,
    )

    delivery = DeliveryService(
        applications_path,
        couriers_path,
    )

    delivery.register_application(
        Application("A1", "Иван", "Москва", "2026-11-10")
    )

    delivery.register_application(
        Application("A2", "Пётр", "Казань", "2026-11-11")
    )

    delivery.assign_courier("A1", "C1")
    delivery.cancel_delivery("A1")
    delivery.assign_courier("A2", "C1")

    selected = filter_applications(
        delivery.get_all(),
        courier_id="C1",
        known_courier_ids=["C1"],
    )

    assert [item.id for item in selected] == ["A1", "A2"]

    output = tmp_path / "report.xlsx"

    ExportService.export_to_xlsx(
        selected,
        output,
        "2026-11-12",
    )

    workbook = load_workbook(output)

    data_sheet = workbook["Данные"]

    assert data_sheet.max_row == 3
    assert data_sheet["A2"].value == "A1"
    assert data_sheet["A3"].value == "A2"

    summary = {
        workbook["Итоги"].cell(row, 1).value:
        workbook["Итоги"].cell(row, 2).value
        for row in range(2, workbook["Итоги"].max_row + 1)
    }

    assert summary["отменена"] == 1
    assert summary["назначена"] == 1

    workbook.close()