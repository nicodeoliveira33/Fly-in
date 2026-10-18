

class ParseError(Exception):
    """Raised when map file is invalid."""


class Parser:
    """Parser to read and validate map file."""

    def parse(self, file_path: str) -> None:
        """Parse and validate the map file.

        Args:
            file_path: Path to map file.
        """
        with open(file_path) as file:
            for number, line in enumerate(file, start=1):
                line = line.strip()
                if line == "" or line.startswith("#"):
                    continue
                parts = line.split(':', 1)
                if len(parts) < 2:
                    raise ParseError(f"line {number}: missing colon")
                print(number, parts[0])
