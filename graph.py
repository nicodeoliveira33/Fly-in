from zone import Zone
from connection import Connection


class Graph:
    """Map with zones and connections between zones."""

    def __init__(self) -> None:
        """Create an empty graph."""
        self.zones: dict[str, Zone] = {}
        self.connections: dict[str, list[Connection]] = {}
        self.start: Zone | None = None
        self.end: Zone | None = None
        self.nb_drones: int = 0

    def add_zone(self, zone: Zone) -> None:
        """Add zone to graph, without connection.

        Args:
            zone: Zone to add to graph.
        """
        self.zones[zone.name] = zone
        self.connections[zone.name] = []

    def add_connection(self, connection: Connection) -> None:
        """Add a connection to the lists of both its zones.

        Args:
            connection: Connection between zones to add to graph.
        """
        self.connections[connection.zone_a.name].append(connection)
        self.connections[connection.zone_b.name].append(connection)
