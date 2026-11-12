from src.core.overdue_manager import (
    is_overdue,
    get_overdue_applications,
)


def test_overdue_application():
    application = {
        "id": "1",
        "deadline": "2026-11-09",
        "status": "новая",
    }

    assert is_overdue(application, "2026-11-10") is True


def test_same_deadline_is_not_overdue():
    application = {
        "id": "1",
        "deadline": "2026-11-10",
        "status": "новая",
    }

    assert is_overdue(application, "2026-11-10") is False


def test_delivered_application_is_not_overdue():
    application = {
        "id": "1",
        "deadline": "2026-11-09",
        "status": "доставлена",
    }

    assert is_overdue(application, "2026-11-10") is False


def test_get_overdue_applications():
    applications = [
        {"id": "2", "deadline": "2026-11-08", "status": "новая"},
        {"id": "1", "deadline": "2026-11-09", "status": "назначена"},
        {"id": "3", "deadline": "2026-11-10", "status": "новая"},
    ]

    result = get_overdue_applications(
        applications,
        "2026-11-10"
    )

    assert [item["id"] for item in result] == ["2", "1"]

def test_cancelled_application_is_not_overdue():
    application = {
        "id": "1",
        "deadline": "2026-11-09",
        "status": "отменена",
    }

    assert is_overdue(application, "2026-11-10") is False


def test_assigned_application_is_overdue():
    application = {
        "id": "1",
        "deadline": "2026-11-11",
        "status": "назначена",
    }

    assert is_overdue(application, "2026-11-12") is True