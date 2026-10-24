from graph import Graph
from drone import Drone
from pathfinder import Pathfinder
from zone import ZoneType, Zone
from colors import ColorOutput


class Simulation:
    """Plan each drone's path and run the simulation turn by turn."""
    def __init__(self, graph: Graph) -> None:
        """Plan the drones' paths and prepare the zone occupancy.

        Args:
            graph: Parsed graph to simulate.

        Raises:
            ValueError: If the graph has no start or end zone.
            NoPathError: If the end zone cannot be reached from the start zone.
        """
        self.graph: Graph = graph
        self.pathfinder: Pathfinder = Pathfinder(graph)
        self.start: Zone = self.pathfinder.start
        self.end: Zone = self.pathfinder.end
        self.drones: list[Drone] = self._create_drones()
        self.occupancy: dict[str, int] = {}
        for zone_name in self.graph.zones:
            self.occupancy[zone_name] = 0
        self.occupancy[self.start.name] = graph.nb_drones

    def run(self) -> None:
        """Run simulation turn by turn and print each turn's moves.

        Raises:
            ValueError: If two consecutive zones of a path are not connected.
        """
        while not all(drone.is_delivered() for drone in self.drones):
            moves: list[str] = []
            link_usage: dict[str, int] = {}
            for drone in self.drones:
                if drone.is_delivered():
                    continue
                current_z_name = drone.path[drone.position]
                current_zone = self.graph.zones[current_z_name]
                if drone.flying:
                    drone.flying = False
                    moves.append(ColorOutput.format_move(drone, current_zone))
                    continue
                next_z_name = drone.path[drone.position + 1]
                next_zone = self.graph.zones[next_z_name]
                if (next_zone is not self.end
                   and self.occupancy[next_z_name] >= next_zone.max_drones):
                    continue

                connection = (self.graph.find_connection(current_zone,
                                                         next_zone))
                if connection is None:
                    raise ValueError("no connection between "
                                     f"{current_z_name} and {next_z_name}")
                connect_name = (f"{connection.zone_a.name}-"
                                f"{connection.zone_b.name}")
                if (link_usage.get(connect_name, 0)
                   >= connection.max_link_capacity):
                    continue
                link_usage[connect_name] = link_usage.get(connect_name, 0) + 1
                self.occupancy[current_z_name] -= 1
                self.occupancy[next_z_name] += 1
                drone.position += 1
                if next_zone.zone_type is ZoneType.RESTRICTED:
                    drone.flying = True
                    drone_text = (ColorOutput.colorize(f"D{drone.drone_id}",
                                  ColorOutput.FLYING_COLOR))
                    moves.append(f"{drone_text}-"
                                 f"{current_z_name}-{next_z_name}")
                    continue
                moves.append(ColorOutput.format_move(drone, next_zone))
            print(" ".join(moves))

    def _create_drones(self) -> list[Drone]:
        """Create the drones, giving each one a path that accounts
        for the drones planned before it.

        Returns:
            List of created drones.

        Raises:
            NoPathError: If the end zone cannot be reached from the start zone.
        """
        drones_list: list[Drone] = []
        load: dict[str, int] = {}
        for drone_id in range(1, self.graph.nb_drones + 1):
            path = self.pathfinder.find_path(load)
            for zone_name in path[1:-1]:
                load[zone_name] = load.get(zone_name, 0) + 1
            drone = Drone(drone_id, path)
            drones_list.append(drone)
        return drones_list
