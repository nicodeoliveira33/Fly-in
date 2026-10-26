from graph import Graph
from zone import Zone
from connection import Connection


def _build_graph() -> tuple[Graph, Zone, Zone, Zone, Connection]:
    """Build a graph with three zones and one connection between A and B.

    Returns:
        The graph, zones A, B, C and the connection A-B.
    """

    graph = Graph()
    zone_a = Zone("A", 0, 0)
    zone_b = Zone("B", 1, 2)
    zone_c = Zone("C", 3, 4)
    connect_a_b = Connection(zone_a, zone_b)
    graph.add_zone(zone_a)
    graph.add_zone(zone_b)
    graph.add_zone(zone_c)
    graph.add_connection(connect_a_b)
    return (graph, zone_a, zone_b, zone_c, connect_a_b)


def test_find_connection() -> None:
    """Check if find_connection returns created connection."""
    graph, zone_a, zone_b, _, connect_a_b = _build_graph()
    assert graph.find_connection(zone_a, zone_b) is connect_a_b


def test_find_connection_reversed() -> None:
    """Check if find_connection returns reversed created connection."""
    graph, zone_a, zone_b, _, connect_a_b = _build_graph()
    assert graph.find_connection(zone_b, zone_a) is connect_a_b


def test_find_connection_missing() -> None:
    """Check that the same connection
    is found with the zones in reverse order."""
    graph, zone_a, _, zone_c, _ = _build_graph()
    assert graph.find_connection(zone_a, zone_c) is None
