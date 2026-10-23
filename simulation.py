from graph import Graph
from drone import Drone
from zone import ZoneType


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
            occupancy[current_zone] -= 1
            occupancy[next_zone] += 1
            drone.position += 1
            if target.zone_type is ZoneType.RESTRICTED:
                drone.flying = True
                moves.append(f"D{drone.drone_id}-{current_zone}-{next_zone}")
                continue
            moves.append(f"D{drone.drone_id}-{next_zone}")
        print(" ".join(moves))
