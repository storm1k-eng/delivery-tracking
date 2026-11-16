import pytest

from src.core.status_manager import (
    validate_status,
    can_change_status,
    change_status,
)


def test_valid_status():
    assert validate_status("новая") is True


def test_invalid_status():
    with pytest.raises(ValueError):
        validate_status("в пути")


def test_allowed_transition():
    assert can_change_status("новая", "назначена") is True


def test_forbidden_transition():
    assert can_change_status("доставлена", "новая") is False


def test_change_status():
    application = {"status": "новая"}

    change_status(application, "назначена")

    assert application["status"] == "назначена"


def test_final_status_cannot_be_changed():
    application = {"status": "доставлена"}

    with pytest.raises(ValueError):
        change_status(application, "новая")

def test_assigned_application_can_be_completed():
    assert can_change_status("назначена", "доставлена") is True


def test_assigned_application_can_be_cancelled():
    assert can_change_status("назначена", "отменена") is True