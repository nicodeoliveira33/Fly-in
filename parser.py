from graph import Graph
from zone import Zone, ZoneType
from connection import Connection


class ParseError(Exception):
    """Raised when map file is invalid."""


class Parser:
    """Parser to read and validate map file."""

    def parse(self, file_path: str) -> Graph:
        """Parse and validate the map file.

        Args:
            file_path: Path to map file.

        Returns:
            Graph built from the map file.

        Raises:
            ParseError: If the map file is invalid.
        """
        graph = Graph()
        with open(file_path) as file:
            for number, line in enumerate(file, start=1):
                line = line.strip()
                if line == "" or line.startswith("#"):
                    continue
                parts = line.split(':', 1)
                if len(parts) < 2:
                    raise ParseError(f"line {number}: missing colon")
                if parts[0] == "nb_drones":
                    self._parse_nb_drones(graph, parts[1], number)
                elif graph.nb_drones == 0:
                    raise ParseError(
                        f"line {number}: first line must define nb_drones")
                elif parts[0] in ("hub", "start_hub", "end_hub"):
                    self._parse_zone(graph, parts[0], parts[1], number)
                elif parts[0] == "connection":
                    self._parse_connection(graph, parts[1], number)
                else:
                    raise ParseError(
                        f"line {number}: invalid prefix: {parts[0]}")
        if graph.nb_drones == 0:
            raise ParseError("empty map file")
        if graph.start is None:
            raise ParseError("must have one start_hub zone")
        if graph.end is None:
            raise ParseError("must have one end_hub zone")
        return graph

    def _parse_nb_drones(self, graph: Graph,
                         value: str, number: int) -> None:
        """Parse and validate the nb_drones value.

        Args:
            graph: Graph being built.
            value: Text after colon.
            number: Number of line in map file.
        """
        if graph.nb_drones != 0:
            raise ParseError(
                f"line {number}: nb_drones defined more than once")
        try:
            drones = int(value)
        except ValueError:
            raise ParseError(f"line {number}: "
                             "number of drones must be an integer")
        if drones < 1:
            raise ParseError(
                f"line {number}: "
                "number of drones must be positive")
        graph.nb_drones = drones

    def _parse_zone(self, graph: Graph, prefix: str,
                    value: str, number: int) -> None:
        """Parse and validate zones values.

        Args:
            graph: Graph being built.
            prefix: Zone prefix.
            value: Text after colon.
            number: Number of line in map file.

        """
        if prefix == "start_hub" and graph.start is not None:
            raise ParseError(f"line {number}: zone start_hub must be unique")
        if prefix == "end_hub" and graph.end is not None:
            raise ParseError(f"line {number}: zone end_hub must be unique")
        data = value.split('[', 1)
        name_coord = data[0].split()
        if len(name_coord) != 3:
            raise ParseError(f"line {number}: expected <name> <x> <y>")
        name = name_coord[0]
        if '-' in name:
            raise ParseError(
                f"line {number}: zone names can't use dashes: '-'")
        if name in graph.zones:
            raise ParseError(f"line {number}: zone name must be unique")
        try:
            coord_x = int(name_coord[1])
            coord_y = int(name_coord[2])
        except ValueError:
            raise ParseError(f"line {number}: coordinates must be integers")
        zone = Zone(name, coord_x, coord_y)
        if len(data) > 1:
            metadata = self._parse_metadata(data[1],
                                            ("zone", "color", "max_drones"),
                                            number)
            if prefix in ("start_hub", "end_hub"):
                metadata.pop("max_drones", None)
            self._apply_zone_metadata(zone, metadata, number)
        if (prefix in ("start_hub", "end_hub")
           and zone.zone_type is ZoneType.BLOCKED):
            raise ParseError(f"line {number}: {prefix} cannot be blocked")
        if prefix == "start_hub":
            zone.max_drones = graph.nb_drones
            graph.start = zone
        elif prefix == "end_hub":
            zone.max_drones = graph.nb_drones
            graph.end = zone
        graph.add_zone(zone)

    def _parse_metadata(self, data: str,
                        allowed_keys: tuple[str, ...],
                        number: int) -> dict[str, str]:
        """Parse and validate metadata.

        Args:
            data: Values after [ .
            allowed_keys: Allowed keys in metadata.
            number: Number of line in map file.

        Returns:
            Dict with metadata.
        """
        if not data.endswith(']'):
            raise ParseError(
                f"line {number}: metadata block must end with ']'")
        clean_data = data[:-1].split()
        if not clean_data:
            raise ParseError(
                f"line {number}: empty metadata block")
        metadata: dict[str, str] = {}
        for tag in clean_data:
            try:
                key, value = tag.split("=", 1)
            except ValueError:
                raise ParseError(
                    f"line {number}: metadata must contain key=value")
            if key not in allowed_keys:
                raise ParseError(f"line {number}: invalid key: {key}")
            if key in metadata:
                raise ParseError(
                    f"line {number}: repeated key: {key}")
            if not value:
                raise ParseError(
                    f"line {number}: empty value for key: {key}")
            metadata[key] = value
        return metadata

    def _apply_zone_metadata(self,
                             zone: Zone,
                             data: dict[str, str], number: int) -> None:
        """Apply metadata in zone.

        Args:
            zone: Zone being built.
            data: Metadata keys and values.
            number: Line number in map file.
        """
        if "zone" in data:
            try:
                zone.zone_type = ZoneType(data['zone'])
            except ValueError:
                raise ParseError(
                    f"line {number}: invalid zone type {data['zone']}")
        if "color" in data:
            zone.color = data["color"]
        if "max_drones" in data:
            try:
                max_drones = int(data["max_drones"])
            except ValueError:
                raise ParseError(
                    f"line {number}: max drones must be positive integer")
            if max_drones < 1:
                raise ParseError(
                    f"line {number}: max drones must be positive integer")
            zone.max_drones = max_drones

    def _parse_connection(self, graph: Graph, value: str, number: int) -> None:
        """Parse and validate connection line in map line.

        Args:
            graph: Graph being built.
            value: Text after colon.
            number: Line number in map file.
        """
        connect = value.split('[', 1)
        connect_name = connect[0].split()
        if len(connect_name) != 1:
            raise ParseError(
                f"line {number}: "
                "expected connection: <zone_a-zone_b> <[metadata]>")
        names = connect_name[0].split('-')
        if len(names) != 2:
            raise ParseError(
                f"line {number}: "
                f"connection can only connect two zones: {connect_name[0]}")
        if names[0] == names[1]:
            raise ParseError(
                f"line {number}: "
                "connection can only connect two different zones")
        for name in names:
            if name not in graph.zones:
                raise ParseError(f"line {number}: unknown zone: {name}")
        zone_a = graph.zones[names[0]]
        zone_b = graph.zones[names[1]]
        if graph.find_connection(zone_a, zone_b) is not None:
            raise ParseError(
                f"line {number}: no duplicate connections allowed")
        connection = Connection(zone_a, zone_b)
        if len(connect) > 1:
            m_data = self._parse_metadata(connect[1],
                                          ("max_link_capacity",), number)
            try:
                max_link_capacity = int(m_data["max_link_capacity"])
            except ValueError:
                raise ParseError(
                    f"line {number}: "
                    "max_link_capacity value must be an integer")
            if max_link_capacity < 1:
                raise ParseError(
                    f"line {number}: "
                    "max_link_capacity value must be a positive integer")
            connection.max_link_capacity = max_link_capacity
        graph.add_connection(connection)
