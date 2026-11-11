STATUSES = ("новая", "назначена", "доставлена", "отменена")

FINAL_STATUSES = ("доставлена", "отменена")

ALLOWED_TRANSITIONS = {
    "новая": ("назначена", "отменена"),
    "назначена": ("доставлена", "отменена"),
    "доставлена": (),
    "отменена": (),
}


def validate_status(status):
    if status not in STATUSES:
        raise ValueError(f"Недопустимый статус: {status}")
    
    return True


def can_change_status(current_status, new_status):
    validate_status(current_status)
    validate_status(new_status)

    return new_status in ALLOWED_TRANSITIONS[current_status]


def change_status(application, new_status):
    current_status = application["status"]

    if not can_change_status(current_status, new_status):
        raise ValueError(
            f"Нельзя изменить статус с «{current_status}» на «{new_status}»"
        )

    application["status"] = new_status
    return application