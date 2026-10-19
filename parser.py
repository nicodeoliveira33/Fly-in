from graph import Graph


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
                    pass
                elif parts[0] == "connection":
                    pass
                else:
                    raise ParseError(
                        f"line {number}: invalid prefix: {parts[0]}")
                print(number, parts[0])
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
