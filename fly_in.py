import sys
from pathfinder import find_path
from parser import Parser, ParseError
from simulation import create_drones, simulate


def main() -> None:
    """Run the program."""
    if len(sys.argv) != 2:
        print("Usage: python3 fly_in.py <map_file>")
        sys.exit(1)
    parser = Parser()
    try:
        graph = parser.parse(sys.argv[1])
    except (ParseError, OSError) as error:
        print(f"Error on map_file: {error}")
        sys.exit(1)
    path = find_path(graph)
    if not path:
        print("Error: no path from start to end")
        sys.exit(1)
    drones = create_drones(graph, path)
    simulate(graph, drones)


if __name__ == "__main__":
    main()
