from enum import Enum


class ZoneType(Enum):

    """Types a zone can have, set by the zone= tag in the map file."""

    NORMAL = "normal"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"
    PRIORITY = "priority"
