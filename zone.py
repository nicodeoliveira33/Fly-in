from enum import Enum
from dataclasses import dataclass


class ZoneType(Enum):
    """Types a zone can have, set by the zone= tag in the map file."""

    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"
    PRIORITY = "priority"


@dataclass
class Zone:
    """A zone of the map, read from a start_hub, end_hub or hub line."""

    name: str
    coord_x: int
    coord_y: int
    zone_type: ZoneType = ZoneType.NORMAL
    color: str | None = None
    max_drones: int = 1
