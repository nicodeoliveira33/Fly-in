from dataclasses import dataclass


@dataclass
class Drone:
    """A drone to travel the map."""

    drone_id: int
    path: list[str]
    position: int = 0
    flying: bool = False
