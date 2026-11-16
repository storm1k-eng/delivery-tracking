from src.core.status_manager import STATUSES
from src.core.date_validator import parse_date



def _value(application, field):
    if isinstance(application, dict):
        return application.get(field)
    return getattr(application, field)



def filter_applications(applications, status=None, courier_id=None,
                        known_courier_ids=None):
    status = str(status or "").strip()
    courier_id = str(courier_id or "").strip()


    if status and status not in STATUSES:
        raise ValueError(f"Недопустимый статус: {status}")


    if courier_id:
        if known_courier_ids is None or courier_id not in {
            str(item) for item in known_courier_ids
        }:
            raise ValueError(f"Курьер {courier_id} не найден")


    selected = []
    for application in applications:
        if status and _value(application, "status") != status:
            continue
        if courier_id and str(_value(application, "courier_id") or "") != courier_id:
            continue
        selected.append(application)


    return sorted(
        selected,
        key=lambda item: (
            parse_date(_value(item, "deadline")),
            str(_value(item, "id")),
        ),
    )   