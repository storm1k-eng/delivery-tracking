from dataclasses import dataclass


@dataclass
class Courier:
    id: str
    name: str

    def __post_init__(self):
        self.id = str(self.id or "").strip()
        self.name = str(self.name or "").strip()

        if not self.id:
            raise ValueError("ID курьера не может быть пустым")

        if not self.name:
            raise ValueError("Имя курьера не может быть пустым")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            name=data.get("name"),
        )