from datetime import date

from src.core.date_validator import parse_date


ACTIVE_STATUSES = ("новая", "назначена")


def is_overdue(application, control_date=None):
    if application["status"] not in ACTIVE_STATUSES:
        return False

    deadline = parse_date(application["deadline"])
    control = parse_date(control_date) if control_date else date.today()

    return deadline < control


def get_overdue_applications(applications, control_date=None):
    overdue = [
        application
        for application in applications
        if is_overdue(application, control_date)
    ]

    return sorted(
        overdue,
        key=lambda application: (
            parse_date(application["deadline"]),
            str(application["id"])
        )
    )