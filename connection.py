from dataclasses import dataclass
from zone import Zone


@dataclass
class Connection:
    """A connection between two zones, read from a connection line."""

    zone_a: Zone
    zone_b: Zone
    max_link_capacity: int = 1

    def other_end(self, current: Zone) -> Zone:
        """Tell which zone is in the other end of the connection.

        Args:
            current: Zone where the drone is at the moment.

        Returns:
            Zone in the other end of the connection.
        """
        if current is self.zone_a:
            return self.zone_b
        return self.zone_a
