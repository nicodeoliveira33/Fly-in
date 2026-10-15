from dataclasses import dataclass
from zone import Zone


@dataclass
class Connection:
    """A connection between two zones, read from connection line."""

    zone_a: Zone
    zone_b: Zone
    max_link_capacity: int = 1
