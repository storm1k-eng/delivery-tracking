from datetime import date

from src.core.date_validator import parse_date


ACTIVE_STATUSES = ("новая", "назначена")


def _value(application, key):
    if isinstance(application, dict):
        return application.get(key)

    return getattr(application, key)


def is_overdue(application, control_date=None):
    status = _value(application, "status")

    if status not in ACTIVE_STATUSES:
        return False

    deadline = parse_date(_value(application, "deadline"))

    if control_date is None:
        control = date.today()
    else:
        control = parse_date(control_date)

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
            parse_date(_value(application, "deadline")),
            str(_value(application, "id"))
        )
    )