from datetime import date, datetime

import pytest

from src.core.date_validator import (
    parse_date,
    validate_date,
    is_past_date,
)


def test_parse_date_from_string():
    result = parse_date("2026-11-15")

    assert result == date(2026, 11, 15)


def test_parse_date_from_date():
    original = date(2026, 11, 15)

    assert parse_date(original) == original


def test_parse_date_from_datetime():
    original = datetime(2026, 11, 15, 12, 30)

    assert parse_date(original) == date(2026, 11, 15)


@pytest.mark.parametrize(
    "value",
    [
        "15.11.2026",
        "неверная дата",
        "2026-02-30",
        "",
        None,
    ],
)
def test_parse_date_rejects_invalid_values(value):
    with pytest.raises((ValueError, TypeError)):
        parse_date(value)


def test_validate_date():
    assert validate_date("2026-11-15") is True


def test_validate_date_rejects_invalid_value():
    with pytest.raises((ValueError, TypeError)):
        validate_date("неверная дата")


def test_is_past_date():
    assert is_past_date("2026-11-10", date(2026, 11, 11)) is True


def test_today_is_not_past_date():
    assert is_past_date("2026-11-11", date(2026, 11, 11)) is False


def test_future_date_is_not_past_date():
    assert is_past_date("2026-11-12", date(2026, 11, 11)) is False