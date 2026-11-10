import pytest
from datetime import date

from src.core.date_validator import parse_date, validate_date, is_past_date


def test_parse_valid_date():
    assert parse_date("2026-11-10") == date(2026, 11, 10)


def test_validate_valid_date():
    assert validate_date("2026-11-10") is True


def test_invalid_date():
    with pytest.raises(ValueError):
        validate_date("2026-15-40")


def test_wrong_format():
    with pytest.raises(ValueError):
        validate_date("10.11.2026")


def test_past_date():
    assert is_past_date("2026-11-09", "2026-11-10") is True


def test_same_date_is_not_past():
    assert is_past_date("2026-11-10", "2026-11-10") is False