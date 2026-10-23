import sys
from pathfinder import NoPathError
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
        drones = create_drones(graph)
    except (ParseError, OSError, NoPathError, UnicodeDecodeError) as error:
        print(f"Error on map_file: {error}")
        sys.exit(1)
    simulate(graph, drones)


if __name__ == "__main__":
    main()
