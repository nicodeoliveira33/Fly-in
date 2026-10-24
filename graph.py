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

    def find_connection(self, zone_a: Zone, zone_b: Zone) -> Connection | None:
        """Find the connection between zones.

        Args:
            zone_a: One end of the connection.
            zone_b: The other end of the connection.

        Returns:
            The connection between zone_a and zone_b.

            Or None if they are not connected.
        """
        for connection in self.connections[zone_a.name]:
            if connection.other_end(zone_a) is zone_b:
                return connection
        return None
