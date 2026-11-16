import pytest

from src.models.application import Application
from src.services.search_service import SearchService


class FakeDeliveryService:
    def get_all(self):
        return [
            Application(
                "A1",
                "Дарья Мельникова",
                "Москва",
                "2026-11-10",
            ),
            Application(
                "A2",
                "Наргиза Зоирова",
                "Казань",
                "2026-11-11",
            ),
            Application(
                "A3",
                "Иван Петров",
                "Тула",
                "2026-11-12",
            ),
        ]


def test_search_by_exact_id():
    result = SearchService(FakeDeliveryService()).search("a2")

    assert [item.id for item in result] == ["A2"]


def test_search_by_part_of_name_case_insensitive():
    result = SearchService(FakeDeliveryService()).search("ЗОИ")

    assert [item.id for item in result] == ["A2"]


def test_search_returns_empty_when_not_found():
    result = SearchService(FakeDeliveryService()).search("нет такого")

    assert result == []


def test_search_rejects_empty_query():
    with pytest.raises(ValueError):
        SearchService(FakeDeliveryService()).search(" ")


def test_search_finds_application_by_recipient_name():
    service = SearchService(FakeDeliveryService())

    result = service.search("Дарья")

    assert len(result) == 1
    assert result[0].id == "A1"
    assert result[0].recipient_name == "Дарья Мельникова"