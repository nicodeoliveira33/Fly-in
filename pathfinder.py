import heapq
from graph import Graph
from zone import ZoneType, Zone


class NoPathError(Exception):
    """Raised when the end zone can't be reached."""


class Pathfinder:
    """Find lowest-cost paths between the start and end zones of a graph."""
    def __init__(self, graph: Graph) -> None:
        """Store the graph and check that it has a start and end zones.

        Args:
            graph: Parsed graph to search.

        Raises:
            ValueError: If the graph has no start or end zone.
        """
        start = graph.start
        end = graph.end
        if start is None:
            raise ValueError("graph has no start zone")
        if end is None:
            raise ValueError("graph has no end zone")
        self.start: Zone = start
        self.end: Zone = end
        self.graph: Graph = graph

    def find_path(self, load: dict[str, int]) -> list[str]:
        """Find the lowest-cost path from the start zone to the end zone.

        On equal turn cost, prefer the path with more priority zones.

        Each zone's cost includes the expected wait from the drones
        already planned through it.

        Args:
            load: Planned number of drones passing through each zone.

        Returns:
            Zone names from start to end.

        Raises:
            NoPathError: If the end zone cannot be reached from the start zone.
        """
        pending: list[tuple[int, int, str]] = []
        cost: dict[str, tuple[int, int]] = {}
        previous: dict[str, str] = {}

        heapq.heappush(pending, (0, 0, self.start.name))
        cost[self.start.name] = (0, 0)
        while pending:
            price, non_prior, name = heapq.heappop(pending)
            if name == self.end.name:
                break
            zone = self.graph.zones[name]
            for connection in self.graph.connections[zone.name]:
                neighbour = connection.other_end(zone)
                if neighbour.zone_type is ZoneType.BLOCKED:
                    continue
                expected_wait = (load.get(neighbour.name, 0)
                                 // neighbour.max_drones)
                price_neighbour = neighbour.entry_cost() + expected_wait
                new_price = price + price_neighbour
                new_non_prior = non_prior + (0 if neighbour.zone_type
                                             is ZoneType.PRIORITY else 1)
                if (neighbour.name not in cost
                        or (new_price, new_non_prior) < cost[neighbour.name]):
                    previous[neighbour.name] = zone.name
                    cost[neighbour.name] = (new_price, new_non_prior)
                    heapq.heappush(pending,
                                   (new_price, new_non_prior, neighbour.name))
        if self.end.name not in previous:
            raise NoPathError("no path from "
                              f"{self.start.name} to {self.end.name}")
        path: list[str] = []
        current = self.end.name
        while current != self.start.name:
            path.append(current)
            current = previous[current]
        path.append(self.start.name)
        return path[::-1]
