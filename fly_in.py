import sys
from parser import Parser, ParseError


def main() -> None:
    """Run the program."""
    if len(sys.argv) != 2:
        print("Usage: python3 fly_in.py <map_file>")
        sys.exit(1)
    parser = Parser()
    try:
        parser.parse(sys.argv[1])
    except (ParseError, OSError) as error:
        print(f"Error on map_file: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
