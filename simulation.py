from graph import Graph
from drone import Drone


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
