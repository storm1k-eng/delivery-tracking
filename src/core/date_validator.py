from datetime import date, datetime


def parse_date(value):
    """Преобразует дату в объект date."""
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise ValueError(
            "Дата должна быть строкой или объектом date"
        )

    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError(
            "Неверный формат даты. Используйте ГГГГ-ММ-ДД"
        )


def validate_date(value):
    """Проверяет корректность даты."""
    parse_date(value)
    return True


def is_past_date(value, control_date=None):
    """Проверяет, наступил ли срок раньше контрольной даты."""
    deadline = parse_date(value)
    control = (
        parse_date(control_date)
        if control_date is not None
        else date.today()
    )

    return deadline < control