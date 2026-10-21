import heapq
from graph import Graph
from zone import ZoneType


def find_path(graph: Graph) -> list[str]:
    """Find the lowest-cost path from the start zone to the end zone.

    Args:
        graph: Parsed graph with start and end zones set.

    Returns:
        Zone names from start to end, or an empty list if the end
        cannot be reached.
    """
    start = graph.start
    end = graph.end
    if start is None:
        raise ValueError("graph has no start zone")
    if end is None:
        raise ValueError("graph has no end zone")
    pending: list[tuple[int, str]] = []
    cost: dict[str, int] = {}
    previous: dict[str, str] = {}

    heapq.heappush(pending, (0, start.name))
    cost[start.name] = 0
    while pending:
        price, name = heapq.heappop(pending)
        if name == end.name:
            break
        zone = graph.zones[name]
        for connection in graph.connections[zone.name]:
            neighbour = connection.other_end(zone)
            if neighbour.zone_type is ZoneType.BLOCKED:
                continue
            price_neighbour = neighbour.entry_cost()
            new_price = price + price_neighbour
            if neighbour.name not in cost or new_price < cost[neighbour.name]:
                previous[neighbour.name] = zone.name
                cost[neighbour.name] = new_price
                heapq.heappush(pending, (new_price, neighbour.name))
    if end.name not in previous:
        return []
    path: list[str] = []
    current = end.name
    while current != start.name:
        path.append(current)
        current = previous[current]
    path.append(start.name)
    return path[::-1]
