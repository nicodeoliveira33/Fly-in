from graph import Graph
from drone import Drone
from pathfinder import Pathfinder
from zone import ZoneType, Zone
from colors import colorize, DELIVERED_COLOR, FLYING_COLOR


def create_drones(graph: Graph) -> list[Drone]:
    """Create the drones, giving each one a path that accounts
    for the drones planned before it.

    Args:
        graph: Graph with nb_drones set.

    Returns:
        List of created drones.

    Raises:
        NoPathError: If the end zone cannot be reached from the start zone.
    """
    drones_list: list[Drone] = []
    load: dict[str, int] = {}
    path_finder: Pathfinder = Pathfinder(graph)
    for drone_id in range(1, graph.nb_drones + 1):
        path = path_finder.find_path(load)
        for zone_name in path[1:-1]:
            load[zone_name] = load.get(zone_name, 0) + 1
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
        ValueError: if no connection between zones.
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
            current_z_name = drone.path[drone.position]
            current_zone = graph.zones[current_z_name]
            if drone.flying:
                drone.flying = False
                moves.append(format_move(drone, current_zone))
                continue
            next_z_name = drone.path[drone.position + 1]
            next_zone = graph.zones[next_z_name]
            if (next_zone is not end
               and occupancy[next_z_name] >= next_zone.max_drones):
                continue

            connection = graph.find_connection(current_zone, next_zone)
            if connection is None:
                raise ValueError("no connection between "
                                 f"{current_z_name} and {next_z_name}")
            connect_name = f"{connection.zone_a.name}-{connection.zone_b.name}"
            if link_usage.get(connect_name, 0) >= connection.max_link_capacity:
                continue
            link_usage[connect_name] = link_usage.get(connect_name, 0) + 1
            occupancy[current_z_name] -= 1
            occupancy[next_z_name] += 1
            drone.position += 1
            if next_zone.zone_type is ZoneType.RESTRICTED:
                drone.flying = True
                drone_text = colorize(f"D{drone.drone_id}", FLYING_COLOR)
                moves.append(f"{drone_text}-{current_z_name}-{next_z_name}")
                continue
            moves.append(format_move(drone, next_zone))
        print(" ".join(moves))


def format_move(drone: Drone, zone: Zone) -> str:
    """Return the colored text of a move.

    Args:
        drone: Drone navigating the map.
        zone: Zone the drone has just entered.

    Returns:
        Formatted text to print.
    """
    drone_color = DELIVERED_COLOR if drone.is_delivered() else None
    drone_text = colorize(f"D{drone.drone_id}", drone_color)
    zone_text = colorize(zone.name, zone.color)
    return f"{drone_text}-{zone_text}"
