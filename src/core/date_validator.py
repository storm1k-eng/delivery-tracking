from datetime import date, datetime


def parse_date(value):
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise ValueError("Дата должна быть строкой или объектом date")

    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("Неверный формат даты. Используйте ГГГГ-ММ-ДД")


def validate_date(value):
    parse_date(value)
    return True


def is_past_date(value, control_date=None):
    deadline = parse_date(value)
    control = parse_date(control_date) if control_date else date.today()
    return deadline < control