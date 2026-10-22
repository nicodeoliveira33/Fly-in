from dataclasses import dataclass


@dataclass
class Drone:
    """A drone to travel the map."""

    drone_id: int
    path: list[str]
    position: int = 0
    flying: bool = False

    def is_delivered(self) -> bool:
        """Return True if drone has reached the end zone."""
        return self.position == len(self.path) - 1
