from dataclasses import dataclass


@dataclass
class Courier:
    id: str
    name: str

    def __post_init__(self):
        self.id = str(self.id).strip()
        self.name = self.name.strip()

        if not self.id:
            raise ValueError("ID курьера не может быть пустым")

        if not self.name:
            raise ValueError("Имя курьера не может быть пустым")