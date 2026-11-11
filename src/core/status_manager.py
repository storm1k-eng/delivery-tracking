STATUSES = (
    "новая",
    "назначена",
    "доставлена",
    "отменена",
)

FINAL_STATUSES = ("доставлена", "отменена")

ALLOWED_TRANSITIONS = {
    "новая": ("назначена", "отменена"),
    "назначена": ("доставлена", "отменена"),
    "доставлена": (),
    "отменена": (),
}


def _get(application, field):
    if isinstance(application, dict):
        return application.get(field)

    return getattr(application, field)


def _set(application, field, value):
    if isinstance(application, dict):
        application[field] = value
    else:
        setattr(application, field, value)


def validate_status(status):
    if status not in STATUSES:
        raise ValueError(f"Недопустимый статус: {status}")

    return True


def can_change_status(current_status, new_status):
    validate_status(current_status)
    validate_status(new_status)

    return new_status in ALLOWED_TRANSITIONS[current_status]


def change_status(application, new_status):
    current_status = _get(application, "status")

    if not can_change_status(current_status, new_status):
        raise ValueError(
            f"Нельзя изменить статус с «{current_status}» "
            f"на «{new_status}»"
        )

    _set(application, "status", new_status)

    return application


def validate_new_application(application):
    """Проверяет начальное состояние новой заявки."""
    status = _get(application, "status")
    courier_id = _get(application, "courier_id") or ""

    validate_status(status)

    if status != "новая":
        raise ValueError(
            "Новая заявка должна иметь статус «новая»"
        )

    if str(courier_id).strip():
        raise ValueError(
            "Новая заявка не может иметь назначенного курьера"
        )

    return True