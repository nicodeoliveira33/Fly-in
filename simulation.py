from graph import Graph
from drone import Drone
from zone import ZoneType, Zone
from connection import Connection


def create_drones(graph: Graph, path: list[str]) -> list[Drone]:
    """Create drones to navigate the map.

    Args:
        graph: Graph with nb_drones set.
        path: Shared route to be taken by the drones.

    Returns:
        List of created drones.
    """
    drones_list: list[Drone] = []
    for drone_id in range(1, graph.nb_drones + 1):
        drone = Drone(drone_id, path)
        drones_list.append(drone)
    return drones_list


def simulate(graph: Graph, drones_list: list[Drone]) -> None:
    """Run simulation turn by turn and print each turn's moves.

    Args:
        graph: Graph with zones and nb_drones set.
        drones_list: List of drones to navigate the map.

    Raises:
        ValueError: If the graph has no start zone.
    """
    start = graph.start
    end = graph.end
    if start is None:
        raise ValueError("graph has no start zone")
    occupancy: dict[str, int] = {}
    for zone_name in graph.zones:
        occupancy[zone_name] = 0
    occupancy[start.name] = graph.nb_drones
    while not all(drone.is_delivered() for drone in drones_list):
        moves: list[str] = []
        link_usage: dict[str, int] = {}
        for drone in drones_list:
            if drone.is_delivered():
                continue
            current_zone = drone.path[drone.position]
            if drone.flying:
                drone.flying = False
                moves.append(f"D{drone.drone_id}-{current_zone}")
                continue
            next_zone = drone.path[drone.position + 1]
            target = graph.zones[next_zone]
            if target is not end and occupancy[next_zone] >= target.max_drones:
                continue
            connection = find_connection(graph,
                                         graph.zones[current_zone], target)
            connect_name = f"{connection.zone_a.name}-{connection.zone_b.name}"
            if link_usage.get(connect_name, 0) >= connection.max_link_capacity:
                continue
            link_usage[connect_name] = link_usage.get(connect_name, 0) + 1
            occupancy[current_zone] -= 1
            occupancy[next_zone] += 1
            drone.position += 1
            if target.zone_type is ZoneType.RESTRICTED:
                drone.flying = True
                moves.append(f"D{drone.drone_id}-{current_zone}-{next_zone}")
                continue
            moves.append(f"D{drone.drone_id}-{next_zone}")
        print(" ".join(moves))


def find_connection(graph: Graph, zone_a: Zone, zone_b: Zone) -> Connection:
    """Find the connection between zones.

    Args:
        graph: Graph with connections set.
        zone_a: One end of the connection.
        zone_b: The other end of the connection.

    Returns:
        The connection between zone_a and zone_b.

    Raises:
        ValueError: If connection doesn't exist.
    """
    for connection in graph.connections[zone_a.name]:
        if connection.other_end(zone_a) is zone_b:
            return connection
    raise ValueError(f"no connection between {zone_a.name} and {zone_b.name}")
