from dataclasses import dataclass
from datetime import date
from enum import Enum 

class DeliveryStatus(Enum):
    NEW = "new"
    ASSIGNED = "assigned"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

@dataclass
class Delivery:
    id: int
    recipient: str
    address: str
    due_date: date
    status: DeliveryStatus = DeliveryStatus.NEW
    courier_id: int | None = None

@dataclass
class Courier:
    id: int
    name: str