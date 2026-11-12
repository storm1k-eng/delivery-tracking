from dataclasses import dataclass

from src.core.date_validator import parse_date


@dataclass
class Application:
    id: str
    recipient_name: str
    address: str
    deadline: object
    status: str = "новая"
    courier_id: str = ""

    def __post_init__(self):
        if self.id is None:
            raise ValueError("ID заявки не может быть None")

        if self.recipient_name is None:
            raise ValueError("Имя получателя не может быть None")

        if self.address is None:
            raise ValueError("Адрес не может быть None")

        self.id = str(self.id).strip()
        self.recipient_name = str(self.recipient_name).strip()
        self.address = str(self.address).strip()

        if not self.id:
            raise ValueError("ID заявки не может быть пустым")

        if not self.recipient_name:
            raise ValueError("Имя получателя не может быть пустым")

        if not self.address:
            raise ValueError("Адрес не может быть пустым")

        self.deadline = parse_date(self.deadline)

        self.courier_id = (
            "" if self.courier_id is None
            else str(self.courier_id).strip()
        )

        if not self.courier_id and self.status == "назначена":
            raise ValueError(
                "Для назначенной заявки необходимо указать курьера"
            )

        allowed_statuses = {
            "новая",
            "назначена",
            "доставлена",
            "отменена",
        }

        if self.status not in allowed_statuses:
            raise ValueError("Недопустимый статус заявки")

    def to_dict(self):
        return {
            "id": self.id,
            "recipient_name": self.recipient_name,
            "address": self.address,
            "deadline": self.deadline.isoformat(),
            "status": self.status,
            "courier_id": self.courier_id,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            recipient_name=data.get("recipient_name"),
            address=data.get("address"),
            deadline=data.get("deadline"),
            status=data.get("status", "новая"),
            courier_id=data.get("courier_id"),
        )