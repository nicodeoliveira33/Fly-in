import heapq
from graph import Graph
from zone import ZoneType


def find_path(graph: Graph) -> list[str]:
    """Find the lowest-cost path from the start zone to the end zone.

    On equal turn cost, prefer the path with more priority zones.

    Args:
        graph: Parsed graph with start and end zones set.

    Returns:
        Zone names from start to end, or an empty list if the end
        cannot be reached.

    Raises:
        ValueError: If the graph has no start or end zone.
    """
    start = graph.start
    end = graph.end
    if start is None:
        raise ValueError("graph has no start zone")
    if end is None:
        raise ValueError("graph has no end zone")
    pending: list[tuple[int, int, str]] = []
    cost: dict[str, tuple[int, int]] = {}
    previous: dict[str, str] = {}

    heapq.heappush(pending, (0, 0, start.name))
    cost[start.name] = (0, 0)
    while pending:
        price, non_prior, name = heapq.heappop(pending)
        if name == end.name:
            break
        zone = graph.zones[name]
        for connection in graph.connections[zone.name]:
            neighbour = connection.other_end(zone)
            if neighbour.zone_type is ZoneType.BLOCKED:
                continue
            price_neighbour = neighbour.entry_cost()
            new_price = price + price_neighbour
            new_non_prior = non_prior + (0 if neighbour.zone_type
                                         is ZoneType.PRIORITY else 1)
            if (neighbour.name not in cost
                    or (new_price, new_non_prior) < cost[neighbour.name]):
                previous[neighbour.name] = zone.name
                cost[neighbour.name] = (new_price, new_non_prior)
                heapq.heappush(pending,
                               (new_price, new_non_prior, neighbour.name))
    if end.name not in previous:
        return []
    path: list[str] = []
    current = end.name
    while current != start.name:
        path.append(current)
        current = previous[current]
    path.append(start.name)
    return path[::-1]
