from datetime import date, datetime


def parse_date(value):
    """Преобразует дату или ISO-строку в объект date."""
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise ValueError("Дата должна быть строкой или объектом date")

    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(
            "Неверная дата. Используйте формат ГГГГ-ММ-ДД"
        ) from exc


def validate_date(value):
    """Проверяет корректность даты."""
    parse_date(value)
    return True


def is_past_date(value, control_date=None):
    """Проверяет, раньше ли срок контрольной даты."""
    deadline = parse_date(value)

    if control_date is None:
        control = date.today()
    else:
        control = parse_date(control_date)

    return deadline < control