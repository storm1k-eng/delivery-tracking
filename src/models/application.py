from dataclasses import dataclass
from datetime import date

from src.core.date_validator import parse_date
from src.core.status_manager import validate_status


@dataclass
class Application:
    """Модель заявки на доставку."""

    id: str
    recipient_name: str
    address: str
    deadline: date
    status: str = "новая"
    courier_id: str = ""

    def __post_init__(self):
        self.id = str(self.id).strip()
        self.recipient_name = str(self.recipient_name).strip()
        self.address = str(self.address).strip()
        self.courier_id = str(self.courier_id or "").strip()

        if not self.id:
            raise ValueError("Номер заявки не может быть пустым")

        if not self.recipient_name:
            raise ValueError("Имя получателя не может быть пустым")

        if not self.address:
            raise ValueError("Адрес не может быть пустым")

        self.deadline = parse_date(self.deadline)
        validate_status(self.status)

    def to_dict(self):
        """Преобразует заявку в словарь для CSV."""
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
        """Создаёт заявку из словаря CSV."""
        return cls(
            id=data["id"],
            recipient_name=data["recipient_name"],
            address=data["address"],
            deadline=data["deadline"],
            status=data.get("status") or "новая",
            courier_id=data.get("courier_id") or "",
        )